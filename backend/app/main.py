"""
AI 漏洞通知工具 - 主应用
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .models.database import Base, engine
from .api import vulnerabilities, customers, notifications, auth, tasks

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="企业级 AI 驱动的安全漏洞智能通知系统",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(vulnerabilities.router)
app.include_router(customers.router)
app.include_router(notifications.router)
app.include_router(tasks.router)


@app.get("/", tags=["根路径"])
async def root():
    """API 根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "企业级 AI 驱动的安全漏洞智能通知系统",
        "docs": "/docs",
        "endpoints": {
            "vulnerabilities": "/api/vulnerabilities",
            "customers": "/api/customers",
            "notifications": "/api/notifications"
        }
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION
    }


@app.get("/api/stats", tags=["统计信息"])
async def get_stats():
    """获取系统统计信息"""
    from .models.database import SessionLocal, Customer, Vulnerability, Notification, CustomerVulnerability
    
    try:
        db = SessionLocal()
        stats = {
            "customers": db.query(Customer).count(),
            "vulnerabilities": db.query(Vulnerability).count(),
            "notifications": db.query(Notification).count(),
            "customer_vulnerabilities": db.query(CustomerVulnerability).count()
        }
        db.close()
        return {"success": True, "data": stats}
    except Exception as e:
        return {"success": False, "error": str(e), "data": {}}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
