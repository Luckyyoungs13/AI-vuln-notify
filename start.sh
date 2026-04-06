#!/bin/bash

# AI 漏洞通知工具启动脚本

echo "🚀 启动 AI 漏洞通知工具..."

# 创建必要目录
mkdir -p /root/.openclaw/workspace/ai-vuln-notify/backend/models
mkdir -p /root/.openclaw/workspace/ai-vuln-notify/backend/logs

# 进入后端目录
cd /root/.openclaw/workspace/ai-vuln-notify/backend

# 安装 Python 依赖
echo "📦 安装 Python 依赖..."
pip3 install -r requirements.txt -q

# 启动后端服务（后台运行）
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
    
    # 启动前端服务（后台运行）
    echo "🎨 启动前端服务 (端口 5173)..."
    nohup npm run dev -- --host 0.0.0.0 > logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo "前端 PID: $FRONTEND_PID"
fi

# 保存 PID
echo "$BACKEND_PID" > /root/.openclaw/workspace/ai-vuln-notify/backend.pid
echo "$FRONTEND_PID" >> /root/.openclaw/workspace/ai-vuln-notify/backend.pid 2>/dev/null

# 等待服务启动
sleep 5

echo ""
echo "✅ 服务启动完成!"
echo ""
echo "📍 访问地址:"
echo "   前端界面：http://www.kdsec.cloud:5173"
echo "   API 文档：http://www.kdsec.cloud:8000/docs"
echo "   API 地址：http://www.kdsec.cloud:8000"
echo ""
echo "⚠️  请确保域名 www.kdsec.cloud 已解析到本机 IP"
echo ""
