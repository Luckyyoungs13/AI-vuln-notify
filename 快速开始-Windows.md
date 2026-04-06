# 🚀 快速开始 - Windows 部署

## 📦 一键下载打包文件

**下载链接**: http://49.51.245.237:8081/ai-vuln-notify_20260406_122053.tar.gz

或使用 GitHub：
```powershell
git clone https://github.com/Luckyyoungs13/AI-vuln-notify.git
```

---

## ⚡ 5 分钟快速部署（AI-vuln-notify）

### 1️⃣ 环境检查
```powershell
python --version   # 需要 3.10+
node --version     # 需要 18+
git --version
```

### 2️⃣ 克隆项目
```powershell
mkdir C:\Projects
cd C:\Projects
git clone https://github.com/Luckyyoungs13/AI-vuln-notify.git
cd AI-vuln-notify
```

### 3️⃣ 安装依赖
```powershell
# 后端
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 前端
cd ..\frontend
npm install
```

### 4️⃣ 启动服务
```powershell
# 方式一：使用启动脚本（最简单）
cd ..
.\start-windows.bat

# 方式二：手动启动
# 终端 1
cd backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 终端 2
cd ..\frontend
npm run dev
```

### 5️⃣ 访问系统
- 前端：http://localhost:5173
- API 文档：http://localhost:8000/docs

---

## 🎯 Product-Security-Dashboard 快速部署

### 前置要求
- ✅ MySQL 8.0
- ✅ Redis 7.0

### 快速安装 MySQL 和 Redis
```powershell
# 使用 Docker 安装（最简单）
docker run -d -p 3306:3306 -e MYSQL_ROOT_PASSWORD=root mysql:8.0
docker run -d -p 6379:6379 redis:latest
```

### 部署步骤
```powershell
# 1. 克隆项目
cd C:\Projects
git clone https://github.com/Luckyyoungs13/Product-Security-Dashboard.git
cd Product-Security-Dashboard

# 2. 创建数据库
mysql -u root -p -e "CREATE DATABASE security_dashboard CHARACTER SET utf8mb4;"

# 3. 安装依赖
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..\frontend
npm install

# 4. 创建 .env 文件
cd backend
echo DATABASE_URL=mysql+pymysql://root:root@localhost:3306/security_dashboard > .env
echo REDIS_URL=redis://localhost:6379/0 >> .env

# 5. 初始化数据库
python init_db.py

# 6. 启动服务
cd ..
.\start-windows.bat
```

### 访问系统
- 前端：http://localhost:5173
- 初始化用户：`curl -X POST http://localhost:8000/api/auth/init-users`
- 测试账号：admin / Admin@123

---

## 🔧 常见问题速查

### PowerShell 无法运行脚本
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### npm install 太慢
```powershell
npm config set registry https://registry.npmmirror.com
```

### pip 安装失败
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 端口被占用
```powershell
# 查看占用端口的进程
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# 杀死进程
taskkill /PID 12345 /F
```

### 缺少 VC++ 构建工具
下载安装：https://visualstudio.microsoft.com/visual-cpp-build-tools/

---

## 📝 完整文档

详细部署指南请查看：
- **AI-vuln-notify**: [Windows 部署指南.md](./Windows%20部署指南.md)
- **Product-Security-Dashboard**: 项目 README.md

---

## 🆘 需要帮助？

1. 检查项目 README.md
2. 查看 GitHub Issues
3. 检查服务日志

**祝你部署顺利！** 🎉
