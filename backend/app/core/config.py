from pydantic_settings import BaseSettings
from typing import Optional
import os as _os


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "AI 漏洞通知工具"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置
    BASE_DIR: str = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    DATABASE_URL: str = f"sqlite:///{BASE_DIR}/vuln_notify.db"
    
    # JWT 配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 小时
    
    # 邮件配置
    SMTP_HOST: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "noreply@example.com"
    
    # 短信配置 (阿里云)
    SMS_ACCESS_KEY_ID: str = ""
    SMS_ACCESS_KEY_SECRET: str = ""
    SMS_SIGN_NAME: str = "漏洞通知"
    
    # 企业微信配置
    WECOM_WEBHOOK_URL: str = ""
    WECOM_SECRET: str = ""
    
    # 钉钉配置
    DINGTALK_WEBHOOK_URL: str = ""
    DINGTALK_SECRET: str = ""
    
    # Slack 配置
    SLACK_WEBHOOK_URL: str = ""
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 漏洞数据源
    NVD_API_KEY: Optional[str] = None
    CVE_BASE_URL: str = "https://cve.circl.lu/api/cve/"
    
    # AI 模型配置
    MODEL_PATH: str = "./models"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
