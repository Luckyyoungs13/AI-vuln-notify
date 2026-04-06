"""
API 路由 - 客户管理
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.database import Customer, CustomerVulnerability, Vulnerability, get_db
from ..ai.risk_assessment import risk_model
from datetime import datetime

router = APIRouter(prefix="/api/customers", tags=["客户管理"])


@router.get("/list", summary="获取客户列表")
async def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    industry: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取客户列表"""
    query = db.query(Customer)
    
    if industry:
        query = query.filter(Customer.industry == industry)
    
    total = query.count()
    customers = query.order_by(
        Customer.created_at.desc()
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "success": True,
        "data": [
            {
                "id": c.id,
                "name": c.name,
                "industry": c.industry,
                "scale": c.scale,
                "email": c.email,
                "phone": c.phone,
                "contact_person": c.contact_person,
                "created_at": c.created_at.isoformat() if c.created_at else None
            }
            for c in customers
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "pages": (total + page_size - 1) // page_size
        }
    }


@router.post("/create", summary="创建客户")
async def create_customer(
    customer_data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """创建新客户"""
    customer = Customer(
        name=customer_data["name"],
        industry=customer_data.get("industry", "其他"),
        scale=customer_data.get("scale", "medium"),
        email=customer_data.get("email"),
        phone=customer_data.get("phone"),
        contact_person=customer_data.get("contact_person"),
        tech_stack=customer_data.get("tech_stack", []),
        notification_prefs=customer_data.get("notification_prefs", {
            "email": True,
            "sms": False,
            "in_app": True,
            "webhook": False
        })
    )
    
    db.add(customer)
    db.commit()
    db.refresh(customer)
    
    return {
        "success": True,
        "message": "客户创建成功",
        "data": {
            "id": customer.id,
            "name": customer.name,
            "industry": customer.industry,
            "scale": customer.scale
        }
    }


@router.get("/{customer_id}", summary="获取客户详情")
async def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """获取客户详情"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    
    # 获取客户的漏洞关联
    vulns = db.query(CustomerVulnerability).filter(
        CustomerVulnerability.customer_id == customer_id
    ).all()
    
    return {
        "success": True,
        "data": {
            "id": customer.id,
            "name": customer.name,
            "industry": customer.industry,
            "scale": customer.scale,
            "email": customer.email,
            "phone": customer.phone,
            "contact_person": customer.contact_person,
            "tech_stack": customer.tech_stack,
            "notification_prefs": customer.notification_prefs,
            "vulnerability_count": len(vulns),
            "pending_vulns": len([v for v in vulns if v.status == "pending"]),
            "created_at": customer.created_at.isoformat() if customer.created_at else None
        }
    }


@router.post("/{customer_id}/vulnerabilities", summary="为客户分配漏洞")
async def assign_vulnerability(
    customer_id: int,
    vulnerability_id: int = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """为客户分配漏洞并进行风险评估"""
    # 检查客户和漏洞是否存在
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    
    vuln = db.query(Vulnerability).filter(
        Vulnerability.id == vulnerability_id
    ).first()
    if not vuln:
        raise HTTPException(status_code=404, detail="漏洞不存在")
    
    # 检查是否已分配
    existing = db.query(CustomerVulnerability).filter(
        (CustomerVulnerability.customer_id == customer_id) &
        (CustomerVulnerability.vulnerability_id == vulnerability_id)
    ).first()
    
    if existing:
        return {
            "success": False,
            "message": "该漏洞已分配给此客户",
            "data": {"id": existing.id}
        }
    
    # 进行风险评估
    assessment = risk_model.calculate_risk_score(
        cvss_score=vuln.cvss_score or 5.0,
        industry=customer.industry or "其他",
        scale=customer.scale or "medium",
        cwe_id=vuln.cwe_id,
        exploit_available=vuln.exploit_available,
        kev_listed=vuln.kev_listed,
        patch_available=vuln.patch_available
    )
    
    # 创建关联记录
    cv = CustomerVulnerability(
        customer_id=customer_id,
        vulnerability_id=vulnerability_id,
        risk_score=assessment["risk_score"],
        priority=assessment["priority"],
        status="pending"
    )
    
    db.add(cv)
    db.commit()
    db.refresh(cv)
    
    return {
        "success": True,
        "message": "漏洞分配成功",
        "data": {
            "id": cv.id,
            "risk_score": assessment["risk_score"],
            "priority": assessment["priority"],
            "severity": assessment["severity"],
            "recommendation": assessment["recommendation"]
        }
    }
