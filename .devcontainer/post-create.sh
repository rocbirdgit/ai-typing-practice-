#!/usr/bin/env bash
set -e

echo "=== Installing Python dependencies ==="
cd /workspace/backend
pip install -r requirements.txt

echo "=== Installing Node.js dependencies ==="
cd /workspace/frontend
npm install

echo "=== Initializing database ==="
cd /workspace/backend
python scripts/init_db.py

echo "=== Post-create setup complete ==="
