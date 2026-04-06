"""
API 路由 - 通知管理
"""
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.database import Customer, CustomerVulnerability, Vulnerability, Notification, get_db
from ..notifications.service import notification_service
from ..ai.risk_assessment import risk_model
from datetime import datetime

router = APIRouter(prefix="/api/notifications", tags=["通知管理"])


@router.post("/send", summary="发送漏洞通知")
async def send_notification(
    customer_vuln_id: int = Body(..., embed=True),
    channels: List[str] = Body(["in_app"], embed=True),
    db: Session = Depends(get_db)
):
    """
    向客户发送漏洞通知
    
    channels: ["email", "sms", "in_app", "webhook"]
    """
    # 获取客户漏洞关联
    cv = db.query(CustomerVulnerability).filter(
        CustomerVulnerability.id == customer_vuln_id
    ).first()
    if not cv:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    customer = db.query(Customer).filter(Customer.id == cv.customer_id).first()
    vuln = db.query(Vulnerability).filter(Vulnerability.id == cv.vulnerability_id).first()
    
    if not customer or not vuln:
        raise HTTPException(status_code=404, detail="客户或漏洞不存在")
    
    results = []
    
    # 应用内通知
    if "in_app" in channels:
        result = await notification_service.send_in_app(
            customer_id=customer.id,
            title=f"🔒 安全漏洞通知：{vuln.cve_id}",
            content=f"发现高危漏洞 {vuln.cve_id}，风险评分：{cv.risk_score}，请尽快处理。",
            priority=cv.priority,
            vuln_id=vuln.id
        )
        results.append(result)
        
        # 创建通知记录
        notification = Notification(
            customer_id=customer.id,
            customer_vuln_id=cv.id,
            channel="in_app",
            subject=f"安全漏洞通知：{vuln.cve_id}",
            content=result["message"],
            status="sent" if result["success"] else "failed",
            sent_at=datetime.utcnow() if result["success"] else None
        )
        db.add(notification)
    
    # 邮件通知
    if "email" in channels and customer.email:
        # 生成邮件内容
        html_content = notification_service.generate_email_template(
            customer_name=customer.name,
            vuln_title=vuln.title or vuln.cve_id,
            severity=cv.risk_score >= 80 and "critical" or cv.risk_score >= 60 and "high" or "medium",
            risk_score=cv.risk_score,
            recommendation=risk_model.calculate_risk_score(
                cvss_score=vuln.cvss_score or 5.0,
                industry=customer.industry or "其他",
                scale=customer.scale or "medium",
                cwe_id=vuln.cwe_id,
                exploit_available=vuln.exploit_available,
                kev_listed=vuln.kev_listed,
                patch_available=vuln.patch_available
            )["recommendation"],
            fix_suggestion=vuln.fix_suggestion or "请参考厂商安全公告进行修复",
            vuln_link=""
        )
        
        result = await notification_service.send_email(
            to_email=customer.email,
            subject=f"🔒 安全漏洞通知：{vuln.cve_id}",
            content=html_content,
            html=True
        )
        results.append(result)
        
        notification = Notification(
            customer_id=customer.id,
            customer_vuln_id=cv.id,
            channel="email",
            subject=f"安全漏洞通知：{vuln.cve_id}",
            content=result["message"],
            status="sent" if result["success"] else "failed",
            sent_at=datetime.utcnow() if result["success"] else None
        )
        db.add(notification)
    
    # 短信通知
    if "sms" in channels and customer.phone:
        result = await notification_service.send_sms(
            phone=customer.phone,
            content=f"【安全通知】{vuln.cve_id} 风险评分{cv.risk_score}，请尽快登录系统查看处理。"
        )
        results.append(result)
    
    db.commit()
    
    success_count = len([r for r in results if r.get("success")])
    
    return {
        "success": success_count > 0,
        "message": f"成功发送 {success_count}/{len(results)} 个通知",
        "results": results
    }


@router.post("/batch-send", summary="批量发送通知")
async def batch_send_notifications(
    customer_vuln_ids: List[int] = Body(...),
    channels: List[str] = Body(["in_app", "email"]),
    db: Session = Depends(get_db)
):
    """批量发送漏洞通知"""
    results = []
    
    for cv_id in customer_vuln_ids:
        try:
            result = await send_notification(
                customer_vuln_id=cv_id,
                channels=channels,
                db=db
            )
            results.append({"id": cv_id, **result})
        except Exception as e:
            results.append({"id": cv_id, "success": False, "error": str(e)})
    
    success_count = len([r for r in results if r.get("success")])
    
    return {
        "success": True,
        "message": f"批量发送完成：{success_count}/{len(results)} 成功",
        "results": results
    }


@router.post("/create", summary="创建通知任务")
async def create_notification_task(
    notification_data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """
    创建通知任务并立即发送
    
    - subject: 通知主题
    - content: 通知内容
    - channels: 通知渠道列表 ["email", "sms", "wecom", "dingtalk"]
    - customer_id: 目标客户 ID
    - vulnerability_id: 关联漏洞 ID（可选）
    """
    try:
        # 验证客户
        customer = db.query(Customer).filter(
            Customer.id == notification_data.get("customer_id")
        ).first()
        if not customer:
            return {
                "success": False,
                "message": "客户不存在"
            }
        
        channels = notification_data.get("channels", ["email"])
        subject = notification_data.get("subject", "系统通知")
        content = notification_data.get("content", "")
        
        results = []
        
        # 遍历所有渠道发送通知
        for channel in channels:
            # 创建通知记录
            notif = Notification(
                customer_id=customer.id,
                channel=channel,
                subject=subject,
                content=content,
                status="pending"
            )
            db.add(notif)
            db.commit()
            db.refresh(notif)
            
            # 根据渠道发送
            if channel == "email" and customer.email:
                result = await notification_service.send_email(
                    to_email=customer.email,
                    subject=subject,
                    content=content,
                    html=True
                )
            elif channel == "sms" and customer.phone:
                result = await notification_service.send_sms(
                    phone=customer.phone,
                    content=content
                )
            elif channel == "wecom":
                result = await notification_service.send_wecom(
                    content=f"**{subject}**\n\n{content}",
                    markdown=True
                )
            elif channel == "dingtalk":
                result = await notification_service.send_dingtalk(
                    content=f"**{subject}**\n\n{content}",
                    markdown=True
                )
            else:
                result = {
                    "success": False,
                    "message": f"渠道 {channel} 不可用或缺少配置"
                }
            
            # 更新通知状态
            if result.get("success"):
                notif.status = "sent"
                notif.sent_at = datetime.utcnow()
            else:
                notif.status = "failed"
                notif.error_message = result.get("message", "发送失败")
            
            db.commit()
            
            results.append({
                "channel": channel,
                "success": result.get("success", False),
                "message": result.get("message", "")
            })
        
        return {
            "success": True,
            "message": f"通知任务创建完成，发送 {len(results)} 个渠道",
            "results": results,
            "data": {
                "notification_id": notif.id,
                "customer_name": customer.name,
                "channels": channels
            }
        }
        
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"创建失败：{str(e)}"
        }


@router.get("/history", summary="获取通知历史")
async def get_notification_history(
    customer_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取通知发送历史"""
    query = db.query(Notification)
    
    if customer_id:
        query = query.filter(Notification.customer_id == customer_id)
    
    notifications = query.order_by(
        Notification.created_at.desc()
    ).limit(limit).all()
    
    return {
        "success": True,
        "data": [
            {
                "id": n.id,
                "customer_id": n.customer_id,
                "channel": n.channel,
                "subject": n.subject,
                "status": n.status,
                "sent_at": n.sent_at.isoformat() if n.sent_at else None,
                "created_at": n.created_at.isoformat() if n.created_at else None
            }
            for n in notifications
        ]
    }
