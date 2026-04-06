#!/bin/bash

# AI 漏洞通知工具 - 停止脚本

echo "🛑 停止所有服务..."

# 读取 PID 文件
PID_FILE="/root/.openclaw/workspace/ai-vuln-notify/pids.pid"

if [ -f "$PID_FILE" ]; then
    # 停止所有进程
    while read -r pid; do
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            echo "   停止进程 $pid..."
            kill "$pid"
        fi
    done < "$PID_FILE"
    
    # 删除 PID 文件
    rm -f "$PID_FILE"
    echo "✅ 所有服务已停止"
else
    # 尝试通过进程名停止
    echo "   未找到 PID 文件，尝试通过进程名停止..."
    pkill -f "uvicorn app.main:app"
    pkill -f "celery.*worker"
    pkill -f "celery.*beat"
    pkill -f "npm run dev"
    echo "✅ 已尝试停止所有服务"
fi

echo ""
