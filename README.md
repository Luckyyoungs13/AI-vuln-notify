# AI 漏洞通知系统 (AI Vulnerability Notify)

一个基于 FastAPI + Vue3 的安全漏洞通知管理系统，支持多渠道通知推送。

## 🏗️ 技术栈

**后端:**
- Python 3.10+
- FastAPI
- SQLite
- Uvicorn

**前端:**
- Vue 3
- Vite
- Element Plus
- Vue Router
- Pinia
- Axios

## 📦 本地运行

### 环境要求
- Python 3.10+
- Node.js 18+
- npm 或 pnpm

### 1. 克隆项目
```bash
git clone <your-repo-url>
cd ai-vuln-notify
```

### 2. 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

### 3. 安装前端依赖
```bash
cd frontend
npm install
```

### 4. 启动服务

**方式一：使用启动脚本（推荐）**
```bash
# 启动所有服务
./start.sh

# 或完整启动（包含日志）
./start-full.sh
```

**方式二：手动启动**

终端 1 - 启动后端:
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

终端 2 - 启动前端:
```bash
cd frontend
npm run dev
```

### 5. 访问系统
- 前端：http://localhost:5173
- 后端 API: http://localhost:8000
- API 文档：http://localhost:8000/docs

## 📁 项目结构

```
ai-vuln-notify/
├── backend/              # 后端服务
│   ├── app/
│   │   ├── main.py      # 应用入口
│   │   ├── core/        # 核心配置
│   │   ├── api/         # API 路由
│   │   ├── models/      # 数据模型
│   │   └── db/          # 数据库
│   ├── requirements.txt # Python 依赖
│   └── vuln_notify.db   # SQLite 数据库
├── frontend/            # 前端服务
│   ├── src/
│   │   ├── views/      # 页面组件
│   │   ├── router.js   # 路由配置
│   │   └── main.js     # 应用入口
│   ├── package.json
│   └── vite.config.js
├── start.sh            # 启动脚本
├── stop.sh             # 停止脚本
└── README.md           # 本文件
```

## 🔧 配置

### 后端配置
编辑 `backend/app/core/config.py` 修改相关配置。

### 前端配置
编辑 `frontend/vite.config.js` 修改代理配置。

## 📝 功能特性

- ✅ 用户认证与权限管理
- ✅ 漏洞信息管理
- ✅ 客户管理
- ✅ 多渠道通知（邮件、短信、Webhook 等）
- ✅ 定时任务调度
- ✅ 通知任务管理
- ✅ 数据看板

## 🐛 常见问题

### 端口被占用
修改 `start.sh` 中的端口号，或停止占用端口的进程。

### 前端无法连接后端
检查 `frontend/vite.config.js` 中的代理配置是否正确。

### 数据库错误
确保 `backend/vuln_notify.db` 文件存在且有读写权限。

## 📄 许可证

MIT License
