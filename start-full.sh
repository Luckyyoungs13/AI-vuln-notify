#!/bin/bash

# AI 漏洞通知工具 - 完整启动脚本（包含 Celery）

echo "🚀 启动 AI 漏洞通知工具（完整版）..."

# 创建必要目录
mkdir -p /root/.openclaw/workspace/ai-vuln-notify/backend/logs
mkdir -p /root/.openclaw/workspace/ai-vuln-notify/frontend/logs

# 检查 Redis
echo "📊 检查 Redis 服务..."
if ! command -v redis-cli &> /dev/null; then
    echo "⚠️  未找到 Redis，请确保 Redis 已安装并运行"
    echo "   安装：sudo apt install redis-server"
    echo "   启动：sudo systemctl start redis"
else
    if ! redis-cli ping &> /dev/null; then
        echo "⚠️  Redis 未运行，请启动 Redis 服务"
    else
        echo "✅ Redis 运行正常"
    fi
fi

# 进入后端目录
cd /root/.openclaw/workspace/ai-vuln-notify/backend

# 安装 Python 依赖
echo "📦 安装 Python 依赖..."
pip3 install -r requirements.txt -q

# 启动 Celery Worker
echo "👷 启动 Celery Worker..."
nohup celery -A app.celery_config worker --loglevel=info --concurrency=4 > logs/celery_worker.log 2>&1 &
CELERY_WORKER_PID=$!
echo "Celery Worker PID: $CELERY_WORKER_PID"

# 启动 Celery Beat (定时任务调度器)
echo "⏰ 启动 Celery Beat..."
nohup celery -A app.celery_config beat --loglevel=info > logs/celery_beat.log 2>&1 &
CELERY_BEAT_PID=$!
echo "Celery Beat PID: $CELERY_BEAT_PID"

# 等待 Celery 启动
sleep 3

# 启动后端服务
echo "🔧 启动后端服务 (端口 8000)..."
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# 等待后端启动
sleep 3

# 进入前端目录
cd /root/.openclaw/workspace/ai-vuln-notify/frontend

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 未找到 Node.js，跳过前端启动"
else
    # 安装前端依赖
    echo "📦 安装前端依赖..."
    npm install --silent 2>/dev/null || npm install
    
    # 启动前端服务
    echo "🎨 启动前端服务 (端口 5173)..."
    nohup npm run dev -- --host 0.0.0.0 > logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo "前端 PID: $FRONTEND_PID"
fi

# 保存 PID
echo "$CELERY_WORKER_PID" > /root/.openclaw/workspace/ai-vuln-notify/pids.pid
echo "$CELERY_BEAT_PID" >> /root/.openclaw/workspace/ai-vuln-notify/pids.pid
echo "$BACKEND_PID" >> /root/.openclaw/workspace/ai-vuln-notify/pids.pid
echo "$FRONTEND_PID" >> /root/.openclaw/workspace/ai-vuln-notify/pids.pid 2>/dev/null

# 等待服务启动
sleep 5

echo ""
echo "✅ 所有服务启动完成!"
echo ""
echo "📍 访问地址:"
echo "   前端界面：http://www.kdsec.cloud:5173"
echo "   API 文档：http://www.kdsec.cloud:8000/docs"
echo "   API 地址：http://www.kdsec.cloud:8000"
echo ""
echo "📊 Celery 任务:"
echo "   Worker 日志：tail -f logs/celery_worker.log"
echo "   Beat 日志：tail -f logs/celery_beat.log"
echo ""
echo "🛑 停止服务：./stop.sh"
echo ""
