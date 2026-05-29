#!/bin/bash
# BioLab Tools - 一键启动脚本

echo "🧬 BioLab Tools 启动中..."

# 启动后端
echo "→ 启动后端 (FastAPI on :8000)..."
cd "$(dirname "$0")"
source .venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# 启动前端
echo "→ 启动前端 (Vite on :5173)..."
cd frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ BioLab Tools 已启动!"
echo "   前端: http://localhost:5173"
echo "   后端API: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
