from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from ..core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    """用户表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="user")  # admin, user
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    
    customers = relationship("Customer", back_populates="owner")


class Customer(Base):
    """客户表"""
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    industry = Column(String(100))  # 行业
    scale = Column(String(50))  # 规模：small/medium/large
    email = Column(String(200))
    phone = Column(String(50))
    contact_person = Column(String(100))  # 联系人
    tech_stack = Column(JSON)  # 技术栈
    notification_prefs = Column(JSON)  # 通知偏好
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # 所属用户
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="customers")
    vulnerabilities = relationship("CustomerVulnerability", back_populates="customer")
    notifications = relationship("Notification", back_populates="customer")


class Vulnerability(Base):
    """漏洞表"""
    __tablename__ = "vulnerabilities"
    
    id = Column(Integer, primary_key=True, index=True)
    cve_id = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(500))
    description = Column(Text)
    cvss_score = Column(Float)  # CVSS 分数
    cvss_vector = Column(String(200))
    severity = Column(String(20))  # critical/high/medium/low
    cwe_id = Column(String(50))  # CWE ID
    affected_products = Column(JSON)  # 受影响产品
    published_date = Column(DateTime)
    modified_date = Column(DateTime)
    references = Column(JSON)  # 参考链接
    exploit_available = Column(Boolean, default=False)  # 是否有利用代码
    kev_listed = Column(Boolean, default=False)  # 是否在 CISA KEV 清单
    patch_available = Column(Boolean, default=False)  # 是否有补丁
    patch_info = Column(JSON)  # 补丁信息
    fix_suggestion = Column(Text)  # 修复建议
    raw_data = Column(JSON)  # 原始数据
    created_at = Column(DateTime, default=datetime.utcnow)
    
    customers = relationship("CustomerVulnerability", back_populates="vulnerability")


class CustomerVulnerability(Base):
    """客户 - 漏洞关联表"""
    __tablename__ = "customer_vulnerabilities"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    vulnerability_id = Column(Integer, ForeignKey("vulnerabilities.id"))
    risk_score = Column(Float)  # AI 计算的风险评分
    priority = Column(Integer)  # 优先级 (1-5)
    status = Column(String(50), default="pending")  # pending/notified/confirmed/fixed/ignored
    notified_at = Column(DateTime)
    confirmed_at = Column(DateTime)
    fixed_at = Column(DateTime)
    feedback = Column(JSON)  # 客户反馈
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    customer = relationship("Customer", back_populates="vulnerabilities")
    vulnerability = relationship("Vulnerability", back_populates="customers")


class Notification(Base):
    """通知记录表"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    customer_vuln_id = Column(Integer, ForeignKey("customer_vulnerabilities.id"))
    channel = Column(String(50))  # email/sms/in_app/api
    subject = Column(String(500))
    content = Column(Text)
    status = Column(String(50), default="pending")  # pending/sent/failed/read
    sent_at = Column(DateTime)
    read_at = Column(DateTime)
    error_message = Column(Text)
    extra_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    customer = relationship("Customer", back_populates="notifications")


class NotificationLog(Base):
    """通知发送日志"""
    __tablename__ = "notification_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    notification_id = Column(Integer)
    channel = Column(String(50))
    recipient = Column(String(200))
    status = Column(String(50))
    response = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
