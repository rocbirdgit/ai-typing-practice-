"""
打字竞赛服务模块
管理竞赛房间、玩家连接、比赛流程控制和实时通信
"""
import json
import random
import os
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta


class RaceService:
    """打字竞赛房间管理服务"""
    
    def __init__(self):
        self.rooms: Dict[str, Dict[str, Any]] = {}
        self.connections: Dict[str, str] = {}
        self.player_ws: Dict[str, Any] = {}
        self._cleanup_started = False
        self._load_materials()

    def start_cleanup(self):
        """启动清理任务（在 FastAPI 应用启动时调用）"""
        if not self._cleanup_started:
            self._cleanup_started = True
            asyncio.create_task(self._cleanup_loop())

    def _load_materials(self):
        """从 materials.json 加载竞赛文本素材"""
        materials_path = os.path.join(os.path.dirname(__file__), "..", "materials.json")
        if os.path.exists(materials_path):
            with open(materials_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.materials = data.get("materials", [])
        else:
            self.materials = [
                {"text": "这是一段竞赛打字文本，选手需要尽快完成输入以获得更高分数。速度和准确性都很重要。"},
                {"text": "人工智能正在改变我们的生活方式，从自动驾驶到智能家居，科技进步日新月异。"},
                {"text": "学习编程需要耐心和实践，每天坚持练习才能掌握各种编程语言和开发技巧。"},
                {"text": "网络安全是现代社会的重要议题，保护个人信息和数据安全人人有责。"},
                {"text": "随着互联网的发展，远程办公已经成为一种趋势，工作方式正在发生深刻变革。"}
            ]

    async def _cleanup_loop(self):
        """定期清理过期房间"""
        while True:
            await asyncio.sleep(60)
            self._cleanup_finished_rooms()

    def _cleanup_finished_rooms(self):
        """清理5分钟前的已完成房间"""
        now = datetime.now()
        expired_rooms = []
        for room_id, room in self.rooms.items():
            if room["state"] == "FINISHED" and room.get("finish_time"):
                finish_time = datetime.fromtimestamp(room["finish_time"])
                if now - finish_time > timedelta(minutes=5):
                    expired_rooms.append(room_id)
        
        for room_id in expired_rooms:
            del self.rooms[room_id]

    def _generate_room_id(self) -> str:
        """生成唯一的6位房间号"""
        while True:
            room_id = str(random.randint(100000, 999999))
            if room_id not in self.rooms:
                return room_id

    def _get_random_text(self) -> str:
        """随机获取竞赛文本"""
        if not self.materials:
            return "这是一段竞赛打字文本，选手需要尽快完成输入以获得更高分数。"
        return random.choice(self.materials)["text"]

    def _calc_accuracy(self, original: str, user_input: str) -> float:
        """计算打字准确率"""
        if not original:
            return 0.0
        correct = sum(1 for a, b in zip(original, user_input) if a == b)
        return round(correct / len(original) * 100, 2)

    def _get_players_list(self, room_id: str) -> List[Dict[str, Any]]:
        """获取房间玩家列表（不含WebSocket对象，只返回未断开连接的玩家）"""
        room = self.rooms.get(room_id)
        if not room:
            return []
        return [
            {
                "player_id": pid,
                "nickname": player["nickname"],
                "progress": player["progress"],
                "speed": player["speed"],
                "finished": player["finished"],
                "is_host": pid == room["host_player_id"]
            }
            for pid, player in room["players"].items()
            if not player["disconnected"]
        ]

    async def broadcast(self, room_id: str, message: Dict[str, Any], exclude_player_id: Optional[str] = None):
        """向房间内所有玩家广播消息"""
        room = self.rooms.get(room_id)
        if not room:
            return
        
        msg_str = json.dumps(message)
        for pid, player in room["players"].items():
            if pid == exclude_player_id:
                continue
            ws = player["ws"]
            try:
                await ws.send_text(msg_str)
            except Exception:
                pass

    def create_room(self, player_id: str, nickname: str, ws) -> Dict[str, Any]:
        """创建新房间"""
        room_id = self._generate_room_id()
        room = {
            "room_id": room_id,
            "host_player_id": player_id,
            "players": {
                player_id: {
                    "player_id": player_id,
                    "nickname": nickname,
                    "ws": ws,
                    "progress": 0.0,
                    "speed": 0,
                    "finished": False,
                    "finish_time": None,
                    "accuracy": 0.0,
                    "final_text": "",
                    "disconnected": False,
                    "disconnect_time": None
                }
            },
            "state": "WAITING",
            "text": "",
            "start_time": None,
            "max_players": 10,
            "finish_time": None,
            "countdown_task": None,
            "timeout_task": None
        }
        self.rooms[room_id] = room
        self.connections[player_id] = room_id
        self.player_ws[player_id] = ws
        return room

    def join_room(self, room_id: str, player_id: str, nickname: str, ws) -> tuple:
        """
        加入已有房间
        返回: (room, error_message)
        """
        if room_id not in self.rooms:
            return None, "房间不存在"
        
        room = self.rooms[room_id]
        
        if room["state"] == "PLAYING":
            return None, "比赛已开始，无法加入"
        
        if len(room["players"]) >= room["max_players"]:
            return None, "房间已满（最多10人）"
        
        # 处理昵称重复
        for existing_player in room["players"].values():
            if existing_player["nickname"] == nickname:
                nickname = f"{nickname}_{player_id[:4]}"
        
        room["players"][player_id] = {
            "player_id": player_id,
            "nickname": nickname,
            "ws": ws,
            "progress": 0.0,
            "speed": 0,
            "finished": False,
            "finish_time": None,
            "accuracy": 0.0,
            "final_text": "",
            "disconnected": False,
            "disconnect_time": None
        }
        
        # 当人数>=2时状态变为READY
        if len(room["players"]) >= 2:
            room["state"] = "READY"
        
        self.connections[player_id] = room_id
        self.player_ws[player_id] = ws
        return room, None

    def leave_room(self, player_id: str) -> Optional[Dict[str, Any]]:
        """玩家离开房间"""
        if player_id not in self.connections:
            return None
        
        room_id = self.connections[player_id]
        room = self.rooms.get(room_id)
        
        if not room:
            return None
        
        player = room["players"].get(player_id)
        if player:
            # 比赛中离开判负
            if room["state"] == "PLAYING" and not player["finished"]:
                player["finished"] = True
                player["finish_time"] = 9999
                player["accuracy"] = 0.0
            
            player["disconnected"] = True
            player["disconnect_time"] = datetime.now().timestamp()
        
        del self.connections[player_id]
        if player_id in self.player_ws:
            del self.player_ws[player_id]
        
        active_players = [p for p in room["players"].values() if not p["disconnected"]]
        
        if room["state"] == "PLAYING":
            if len(active_players) <= 1:
                self._finish_game(room_id)
        else:
            if len(room["players"]) == 0:
                del self.rooms[room_id]
                return None
            elif player_id == room["host_player_id"] and active_players:
                new_host = active_players[0]["player_id"]
                room["host_player_id"] = new_host
        
        return room

    async def start_game(self, player_id: str) -> Optional[str]:
        """开始比赛"""
        if player_id not in self.connections:
            return "未加入任何房间"
        
        room_id = self.connections[player_id]
        room = self.rooms.get(room_id)
        
        if not room:
            return "房间不存在"
        
        if room["host_player_id"] != player_id:
            return "只有房主可以开始比赛"
        
        active_players = [p for p in room["players"].values() if not p["disconnected"]]
        if len(active_players) < 2:
            return "至少需要2人才能开始比赛"
        
        # 随机选取文本
        room["text"] = self._get_random_text()
        room["state"] = "PLAYING"
        room["start_time"] = datetime.now().timestamp()
        
        # 广播比赛开始
        await self.broadcast(room_id, {
            "event": "game_started",
            "data": {
                "text": room["text"],
                "countdown": 3
            }
        })
        
        # 3秒倒计时
        await asyncio.sleep(3)
        
        # 重置玩家状态
        for player in room["players"].values():
            if not player["disconnected"]:
                player["progress"] = 0.0
                player["speed"] = 0
                player["finished"] = False
                player["finish_time"] = None
                player["accuracy"] = 0.0
                player["final_text"] = ""
        
        # 启动5分钟超时任务
        room["timeout_task"] = asyncio.create_task(self._game_timeout(room_id))
        
        return None

    async def _game_timeout(self, room_id: str):
        """比赛超时处理"""
        await asyncio.sleep(300)
        room = self.rooms.get(room_id)
        if room and room["state"] == "PLAYING":
            self._finish_game(room_id)

    def update_progress(self, player_id: str, progress: float, speed: int):
        """更新玩家进度"""
        if player_id not in self.connections:
            return
        
        room_id = self.connections[player_id]
        room = self.rooms.get(room_id)
        
        if not room or room["state"] != "PLAYING":
            return
        
        player = room["players"].get(player_id)
        if player and not player["finished"]:
            player["progress"] = round(progress, 2)
            player["speed"] = speed
            
            asyncio.create_task(self.broadcast(room_id, {
                "event": "progress_update",
                "data": {
                    "player_id": player_id,
                    "progress": player["progress"],
                    "speed": player["speed"]
                }
            }, exclude_player_id=player_id))

    def player_finish(self, player_id: str, final_text: str, total_time: float) -> Optional[Dict[str, Any]]:
        """玩家完成比赛"""
        if player_id not in self.connections:
            return None
        
        room_id = self.connections[player_id]
        room = self.rooms.get(room_id)
        
        if not room or room["state"] != "PLAYING":
            return None
        
        player = room["players"].get(player_id)
        if not player or player["finished"]:
            return None
        
        player["finished"] = True
        player["finish_time"] = total_time
        player["accuracy"] = self._calc_accuracy(room["text"], final_text)
        player["final_text"] = final_text
        
        asyncio.create_task(self.broadcast(room_id, {
            "event": "player_finished",
            "data": {
                "player_id": player_id
            }
        }, exclude_player_id=player_id))
        
        if self.check_all_finished(room_id):
            self._finish_game(room_id)
        
        return room

    def check_all_finished(self, room_id: str) -> bool:
        """检查是否所有玩家都已完成"""
        room = self.rooms.get(room_id)
        if not room:
            return False
        
        for player in room["players"].values():
            if not player["finished"] and not player["disconnected"]:
                return False
        return True

    def _finish_game(self, room_id: str):
        """结束比赛并计算排名"""
        room = self.rooms.get(room_id)
        if not room or room["state"] == "FINISHED":
            return
        
        room["state"] = "FINISHED"
        room["finish_time"] = datetime.now().timestamp()
        
        # 取消超时任务
        if room.get("timeout_task"):
            room["timeout_task"].cancel()
        
        # 收集成绩
        results = []
        for pid, player in room["players"].items():
            if player["disconnected"] and not player["finished"]:
                continue
            
            results.append({
                "player_id": pid,
                "nickname": player["nickname"],
                "accuracy": player["accuracy"],
                "wpm": player["speed"],
                "time": round(player["finish_time"], 2) if player["finish_time"] else 0,
                "finished": player["finished"],
                "is_host": pid == room["host_player_id"]
            })
        
        # 按准确率降序、用时升序排序
        results.sort(key=lambda x: (-x["accuracy"], x["time"]))
        
        winner_id = results[0]["player_id"] if results else None
        
        asyncio.create_task(self.broadcast(room_id, {
            "event": "game_over",
            "data": {
                "results": results,
                "winner_id": winner_id
            }
        }))

    def enter_room(self, room_id: str, player_id: str, ws) -> tuple:
        """
        玩家进入已加入的房间（用于页面跳转后重新连接）
        返回: (room, error_message)
        """
        room = self.rooms.get(room_id)
        if not room:
            return None, "房间不存在"
        
        player = room["players"].get(player_id)
        if not player:
            return None, "玩家不在房间中"
        
        player["ws"] = ws
        player["disconnected"] = False
        player["disconnect_time"] = None
        
        self.connections[player_id] = room_id
        self.player_ws[player_id] = ws
        
        return room, None

    def reconnect_player(self, player_id: str, ws) -> tuple:
        """
        玩家断线重连
        返回: (room, error_message)
        """
        if player_id not in self.connections:
            return None, "无法重连，未找到玩家信息"
        
        room_id = self.connections[player_id]
        room = self.rooms.get(room_id)
        
        if not room:
            return None, "房间已不存在"
        
        player = room["players"].get(player_id)
        if not player:
            return None, "玩家信息不存在"
        
        # 检查重连超时（30秒）
        if player["disconnect_time"]:
            disconnect_time = datetime.fromtimestamp(player["disconnect_time"])
            if datetime.now() - disconnect_time > timedelta(seconds=30):
                return None, "重连超时，已判负"
        
        player["ws"] = ws
        player["disconnected"] = False
        player["disconnect_time"] = None
        self.player_ws[player_id] = ws
        
        return room, None


race_service = RaceService()
