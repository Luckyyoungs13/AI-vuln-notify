# 🪟 Windows 本地部署指南

本指南帮助你在 Windows 系统上部署以下两个项目：
- **AI-vuln-notify** - AI 漏洞通知管理系统（GitHub: Luckyyoungs13/AI-vuln-notify）
- **Product-Security-Dashboard** - 产品安全看板（GitHub: Luckyyoungs13/Product-Security-Dashboard）

---

## ⚠️ 重要提示

**Product-Security-Dashboard** 需要额外的服务：
- **MySQL 8.0** - 数据库
- **Redis 7.0** - 缓存

**AI-vuln-notify** 使用 SQLite，无需额外安装数据库。

---

## 📋 环境准备

### 1️⃣ 安装必需软件

#### Python 3.10+
1. 访问 https://www.python.org/downloads/
2. 下载 Python 3.10 或更高版本
3. 运行安装程序，**务必勾选 "Add Python to PATH"**
4. 验证安装：
   ```powershell
   python --version
   ```

#### Node.js 18+
1. 访问 https://nodejs.org/
2. 下载 LTS 版本（推荐）
3. 运行安装程序
4. 验证安装：
   ```powershell
   node --version
   npm --version
   ```

#### Git
1. 访问 https://git-scm.com/download/win
2. 下载并安装 Git for Windows
3. 验证安装：
   ```powershell
   git --version
   ```

#### MySQL 8.0（仅 Product-Security-Dashboard 需要）
1. 访问 https://dev.mysql.com/downloads/installer/
2. 下载 MySQL Installer for Windows
3. 运行安装程序，选择 "Developer Default" 或 "Server only"
4. 设置 root 密码（记住这个密码）
5. 验证安装：
   ```powershell
   mysql --version
   ```

#### Redis（仅 Product-Security-Dashboard 需要）

**方式一：使用 WSL2（推荐）**
```powershell
# 安装 WSL2
wsl --install

# 在 WSL 中安装 Redis
wsl -e bash -c "sudo apt update && sudo apt install redis-server -y"
```

**方式二：使用 Windows 版本**
1. 访问 https://github.com/microsoftarchive/redis/releases
2. 下载 Redis-x64-*.zip
3. 解压到 C:\Redis
4. 运行 `redis-server.exe` 启动

**方式三：使用 Docker（最简单）**
```powershell
docker run -d -p 6379:6379 --name redis redis:latest
```

---

## 📦 项目一：AI-vuln-notify 部署

### 步骤 1：克隆仓库

```powershell
# 创建项目目录
mkdir C:\Projects
cd C:\Projects

# 克隆仓库
git clone https://github.com/Luckyyoungs13/AI-vuln-notify.git
cd AI-vuln-notify
```

### 步骤 2：安装后端依赖

```powershell
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 如果提示执行策略问题，运行：
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 安装依赖
pip install -r requirements.txt
```

### 步骤 3：安装前端依赖

```powershell
# 返回项目根目录
cd ..

# 进入前端目录
cd frontend

# 安装依赖
npm install

# 如果下载慢，使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install
```

### 步骤 4：启动服务

#### 方式一：使用启动脚本（推荐）

```powershell
# 在项目根目录打开两个终端

# 终端 1 - 启动后端
cd C:\Projects\AI-vuln-notify\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 终端 2 - 启动前端
cd C:\Projects\AI-vuln-notify\frontend
npm run dev
```

#### 方式二：使用批处理脚本

创建 `start-windows.bat`：

```batch
@echo off
echo Starting AI-vuln-notify services...

:: Start backend
start "Backend" cmd /k "cd backend && .\venv\Scripts\activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"

:: Start frontend
start "Frontend" cmd /k "cd frontend && npm run dev"

echo Services started!
pause
```

### 步骤 5：访问系统

- **前端界面**: http://localhost:5173
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs

---

## 📦 项目二：Product-Security-Dashboard 部署

### ⚠️ 前置要求

此项目需要：
- ✅ MySQL 8.0 运行中
- ✅ Redis 7.0 运行中

### 步骤 1：克隆仓库

```powershell
# 返回项目目录
cd C:\Projects

# 克隆仓库
git clone https://github.com/Luckyyoungs13/Product-Security-Dashboard.git
cd Product-Security-Dashboard
```

### 步骤 2：创建 MySQL 数据库

```powershell
# 连接到 MySQL（替换 password 为你的 root 密码）
mysql -u root -p

# 在 MySQL 命令行中执行：
CREATE DATABASE security_dashboard CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'dashboard'@'localhost' IDENTIFIED BY 'Dashboard@123';
GRANT ALL PRIVILEGES ON security_dashboard.* TO 'dashboard'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 步骤 3：配置后端

```powershell
# 进入后端目录
cd backend

# 创建环境变量文件
notepad .env
```

**.env 文件内容**：
```env
DATABASE_URL=mysql+pymysql://dashboard:Dashboard@123@localhost:3306/security_dashboard
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 步骤 4：安装后端依赖

```powershell
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

### 步骤 5：初始化数据库

```powershell
# 在 backend 目录执行
python init_db.py
```

### 步骤 6：安装前端依赖

```powershell
# 返回项目根目录
cd ..

# 进入前端目录
cd frontend

# 安装依赖
npm install

# 如果下载慢，使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install
```

### 步骤 7：启动服务

```powershell
# 打开三个终端

# 终端 1 - 启动 Redis（如果使用 Docker）
docker start redis

# 终端 2 - 启动后端
cd C:\Projects\Product-Security-Dashboard\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 终端 3 - 启动前端
cd C:\Projects\Product-Security-Dashboard\frontend
npm run dev
```

### 步骤 8：初始化用户数据

```powershell
# 等待服务启动后，在浏览器或终端执行：
curl -X POST http://localhost:8000/api/auth/init-users
```

### 步骤 9：访问系统

- **前端**: http://localhost:5173
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs

**测试账号**：
| 角色 | 账号 | 密码 |
|------|------|------|
| 安全总监 | admin | Admin@123 |
| 安全工程师 | engineer | Engineer@123 |
| 产品线负责人 | product_owner | Owner@123 |
| 只读用户 | viewer | Viewer@123 |

---

## 🔧 常见问题解决

### 问题 1：PowerShell 无法运行脚本

**错误信息**: `cannot be loaded because running scripts is disabled on this system`

**解决方案**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 问题 2：pip 安装依赖失败

**解决方案**:
```powershell
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题 3：npm install 失败或很慢

**解决方案**:
```powershell
# 使用淘宝镜像
npm config set registry https://registry.npmmirror.com

# 清理缓存
npm cache clean --force

# 重新安装
npm install
```

### 问题 4：端口被占用

**错误信息**: `Address already in use`

**解决方案**:
```powershell
# 查看端口占用
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# 杀死进程（替换 PID 为实际进程 ID）
taskkill /PID 12345 /F

# 或修改启动端口
# 后端：修改 uvicorn 启动命令的 --port 参数
# 前端：修改 vite.config.js 中的 server.port
```

### 问题 5：数据库文件权限问题

**解决方案**:
```powershell
# 确保数据库文件可写
# 右键点击 vuln_notify.db → 属性 → 安全
# 确保当前用户有"写入"权限
```

### 问题 6：缺少 Visual C++ 构建工具

**错误信息**: `Microsoft Visual C++ 14.0 or greater is required`

**解决方案**:
1. 访问 https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. 下载并安装 "Build Tools for Visual Studio"
3. 选择 "C++ build tools"
4. 重启终端后重新运行 `pip install`

---

## 📝 快速启动脚本

### 创建 `start-all.bat`（项目根目录）

```batch
@echo off
chcp 65001 >nul
echo ========================================
echo   AI-vuln-notify Windows 启动脚本
echo ========================================
echo.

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
pause
```

### 创建 `stop-all.bat`

```batch
@echo off
echo 停止所有服务...

:: 停止 Python 进程
taskkill /F /IM python.exe

:: 停止 Node.js 进程
taskkill /F /IM node.exe

echo 所有服务已停止！
pause
```

---

## 🎯 双项目同时运行配置

如果两个项目同时运行，需要避免端口冲突：

### AI-vuln-notify 端口配置
- 后端：8000
- 前端：5173

### Product-Security-Dashboard 端口配置（示例）
- 后端：8001（修改启动命令）
- 前端：5174（修改 vite.config.js）

**修改 Product-Security-Dashboard 前端配置**:

编辑 `frontend/vite.config.js`:
```javascript
export default {
  server: {
    port: 5174,  // 修改为 5174
    proxy: {
      '/api': {
        target: 'http://localhost:8001',  // 修改后端端口
        changeOrigin: true
      }
    }
  }
}
```

---

## 📊 项目对比

| 项目 | 后端端口 | 前端端口 | 数据库 | 主要功能 |
|------|---------|---------|--------|---------|
| AI-vuln-notify | 8000 | 5173 | SQLite | 漏洞通知管理 |
| Product-Security-Dashboard | 8001* | 5174* | 待确认 | 安全仪表板 |

*如需同时运行，建议修改为标注端口

---

## 🔐 安全建议

1. **不要提交 `.env` 文件** 到 Git
2. **定期更新依赖**:
   ```powershell
   pip list --outdated
   pip install --upgrade package-name
   
   npm outdated
   npm update
   ```

3. **使用虚拟环境** 隔离项目依赖
4. **备份数据库文件** 定期复制到其他位置

---

## 📞 需要帮助？

- 查看各项目的 README.md 获取详细说明
- 检查项目 issues 页面是否有类似问题
- 访问官方文档：
  - Python: https://docs.python.org/
  - Node.js: https://nodejs.org/docs/
  - Git: https://git-scm.com/doc

---

**祝你部署顺利！🎉**
