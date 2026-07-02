#!/usr/bin/env bash
set -e

echo "=== Starting backend service ==="
cd /workspace/backend
nohup python main.py > /tmp/backend.log 2>&1 &
sleep 3
if ps aux | grep -v grep | grep "main.py" > /dev/null; then
    echo "Backend started successfully on port 8000"
else
    echo "Warning: Backend may not have started, check /tmp/backend.log"
fi

echo "=== Starting frontend dev server ==="
cd /workspace/frontend
nohup npm run dev -- --host 0.0.0.0 > /tmp/frontend.log 2>&1 &
sleep 5
if ps aux | grep -v grep | grep "vite" > /dev/null; then
    echo "Frontend started successfully on port 5173"
else
    echo "Warning: Frontend may not have started, check /tmp/frontend.log"
fi

echo "=== Services started ==="
echo "- Backend API:  http://localhost:8000"
echo "- API Docs:     http://localhost:8000/docs"
echo "- Frontend:     http://localhost:5173"
