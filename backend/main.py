import sys
from pathlib import Path

# 添加项目内依赖目录到 Python 路径（用于 SQLite 迁移）
_libs_dir = Path(__file__).parent / ".libs"
if _libs_dir.exists() and str(_libs_dir) not in sys.path:
    sys.path.insert(0, str(_libs_dir))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from routers import articles, typing, ai, competitions, pinyin_practice, listening_typing
from services.race_service import race_service
import json
import uuid

app = FastAPI(title="AI酷酷打字", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    race_service.start_cleanup()

app.include_router(articles.router, prefix="/api")
app.include_router(typing.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(competitions.router, prefix="/api")
app.include_router(pinyin_practice.router, prefix="/api/pinyin-practice")
app.include_router(listening_typing.router, prefix="/api")

active_connections: dict = {}

@app.websocket("/ws/competition/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()
    
    if room_id not in active_connections:
        active_connections[room_id] = []
    active_connections[room_id].append(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            for connection in active_connections[room_id]:
                if connection != websocket:
                    await connection.send_text(data)
    except WebSocketDisconnect:
        active_connections[room_id].remove(websocket)
        if not active_connections[room_id]:
            del active_connections[room_id]

@app.websocket("/ws/race/{client_id}")
async def race_websocket_endpoint(websocket: WebSocket, client_id: str):
    await websocket.accept()
    
    player_id = None
    ping_task = None
    
    async def send_error(message: str):
        await websocket.send_text(json.dumps({
            "event": "error",
            "data": {"message": message}
        }))
    
    async def start_ping():
        try:
            while True:
                await websocket.receive_text()
        except:
            pass
    
    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                event = message.get("event")
                payload = message.get("data", {})
                
                if event == "ping":
                    await websocket.send_text(json.dumps({"event": "pong", "data": {}}))
                
                elif event == "create_room":
                    nickname = payload.get("nickname", "Player")
                    player_id = str(uuid.uuid4())
                    room = race_service.create_room(player_id, nickname, websocket)
                    
                    await websocket.send_text(json.dumps({
                        "event": "room_created",
                        "data": {
                            "room_id": room["room_id"],
                            "player_id": player_id,
                            "players": race_service._get_players_list(room["room_id"]),
                            "state": room["state"]
                        }
                    }))
                
                elif event == "join_room":
                    room_id = payload.get("room_id")
                    nickname = payload.get("nickname", "Player")
                    
                    if not room_id:
                        await send_error("请输入房间号")
                        continue
                    
                    player_id = str(uuid.uuid4())
                    room, error_msg = race_service.join_room(room_id, player_id, nickname, websocket)
                    
                    if error_msg:
                        await send_error(error_msg)
                        continue
                    
                    await websocket.send_text(json.dumps({
                        "event": "room_joined",
                        "data": {
                            "room_id": room["room_id"],
                            "player_id": player_id,
                            "players": race_service._get_players_list(room["room_id"]),
                            "state": room["state"]
                        }
                    }))
                    
                    await race_service.broadcast(room_id, {
                        "event": "room_joined",
                        "data": {
                            "room_id": room["room_id"],
                            "players": race_service._get_players_list(room_id)
                        }
                    }, exclude_player_id=player_id)
                
                elif event == "enter_room":
                    enter_room_id = payload.get("room_id")
                    enter_player_id = payload.get("player_id")
                    if not enter_room_id or not enter_player_id:
                        await send_error("缺少房间ID或玩家ID")
                        continue
                    
                    room, error_msg = race_service.enter_room(enter_room_id, enter_player_id, websocket)
                    if error_msg:
                        await send_error(error_msg)
                        continue
                    
                    player_id = enter_player_id
                    await websocket.send_text(json.dumps({
                        "event": "room_joined",
                        "data": {
                            "room_id": room["room_id"],
                            "player_id": player_id,
                            "players": race_service._get_players_list(room["room_id"]),
                            "state": room["state"],
                            "text": room.get("text", "")
                        }
                    }))
                    
                    await race_service.broadcast(enter_room_id, {
                        "event": "room_joined",
                        "data": {
                            "room_id": room["room_id"],
                            "player_id": player_id,
                            "players": race_service._get_players_list(enter_room_id),
                            "state": room["state"]
                        }
                    }, exclude_player_id=player_id)
                
                elif event == "reconnect":
                    reconnect_player_id = payload.get("player_id")
                    if not reconnect_player_id:
                        await send_error("缺少玩家ID")
                        continue
                    
                    room, error_msg = race_service.reconnect_player(reconnect_player_id, websocket)
                    if error_msg:
                        await send_error(error_msg)
                        continue
                    
                    player_id = reconnect_player_id
                    await websocket.send_text(json.dumps({
                        "event": "reconnected",
                        "data": {
                            "room_id": room["room_id"],
                            "player_id": player_id,
                            "players": race_service._get_players_list(room["room_id"]),
                            "state": room["state"],
                            "text": room.get("text", "")
                        }
                    }))
                
                elif event == "start_game":
                    if not player_id:
                        await send_error("请先加入房间")
                        continue
                    
                    error_msg = await race_service.start_game(player_id)
                    if error_msg:
                        await send_error(error_msg)
                
                elif event == "typing_progress":
                    if not player_id:
                        continue
                    progress = payload.get("progress", 0.0)
                    speed = payload.get("speed", 0)
                    race_service.update_progress(player_id, progress, speed)
                
                elif event == "player_finish":
                    if not player_id:
                        continue
                    final_text = payload.get("final_text", "")
                    total_time = payload.get("total_time", 0)
                    race_service.player_finish(player_id, final_text, total_time)
                
                elif event == "leave_room":
                    if player_id:
                        race_service.leave_room(player_id)
                        player_id = None
                
            except json.JSONDecodeError:
                pass
    
    except WebSocketDisconnect:
        if player_id:
            room = race_service.leave_room(player_id)
            if room:
                room_id = room["room_id"]
                await race_service.broadcast(room_id, {
                    "event": "player_left",
                    "data": {
                        "player_id": player_id,
                        "players": race_service._get_players_list(room_id)
                    }
                })
        if ping_task:
            ping_task.cancel()

@app.get("/")
async def root():
    return {"message": "AI酷酷打字 API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
