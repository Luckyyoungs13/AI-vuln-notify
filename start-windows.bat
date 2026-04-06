@echo off
chcp 65001 >nul
cls
echo ========================================
echo   AI-vuln-notify Windows 启动脚本
echo ========================================
echo.

:: 检查虚拟环境
if not exist "backend\venv" (
    echo [错误] 虚拟环境不存在！
    echo 请先运行：cd backend ^&^& python -m venv venv ^&^& .\venv\Scripts\activate ^&^& pip install -r requirements.txt
    pause
    exit /b 1
)

:: 启动后端
echo [1/2] 启动后端服务...
start "AI-Vuln-Notify Backend" cmd /k "cd backend && .\venv\Scripts\activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

:: 等待 3 秒
timeout /t 3 /nobreak >nul

:: 启动前端
echo [2/2] 启动前端服务...
start "AI-Vuln-Notify Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo   服务已启动！
echo   前端：http://localhost:5173
echo   API:  http://localhost:8000
echo   文档：http://localhost:8000/docs
echo ========================================
echo.
echo 按任意键退出此窗口...
pause >nul
