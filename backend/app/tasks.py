"""
Celery 定时任务
"""
from celery import Task
from .celery_config import celery_app
from .models.database import SessionLocal
from datetime import datetime, timedelta
from typing import List, Optional
import json


def get_db_session():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def sync_vulnerabilities(
    self,
    severity: Optional[str] = None,
    keyword: Optional[str] = None,
    days_back: int = 7,
    limit: int = 100
):
    """
    同步漏洞数据
    
    Args:
        severity: 严重性级别 (critical/high/medium/low)
        keyword: 搜索关键词
        days_back: 同步最近 N 天的漏洞
        limit: 同步数量限制
    """
    try:
        from .services.vulnerability_data import vuln_data_service
        from .models.database import Vulnerability
        
        db = next(get_db_session())
        synced_count = 0
        
        # 如果有关键词，搜索相关漏洞
        if keyword:
            vulns = vuln_data_service.search_vulnerabilities(keyword, limit=limit)
            for vuln_data in vulns:
                cve_id = vuln_data.get('cve_id')
                if not cve_id:
                    continue
                
                # 检查是否已存在
                existing = db.query(Vulnerability).filter(
                    Vulnerability.cve_id == cve_id
                ).first()
                
                if existing:
                    # 更新现有记录
                    for key, value in vuln_data.items():
                        if hasattr(existing, key) and value is not None:
                            setattr(existing, key, value)
                else:
                    # 创建新记录
                    vuln = Vulnerability(**vuln_data)
                    db.add(vuln)
                    synced_count += 1
        else:
            # 同步最近漏洞（这里简化处理，实际需要调用 NVD API）
            # 实际应用中应该调用 NVD API 或 CIRCL API
            pass
        
        db.commit()
        
        return {
            'success': True,
            'synced_count': synced_count,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        # 重试机制
        raise self.retry(exc=e, countdown=300)  # 5 分钟后重试


@celery_app.task(bind=True, max_retries=3)
def sync_kev_list(self):
    """
    同步 CISA KEV (Known Exploited Vulnerabilities) 清单
    """
    try:
        import httpx
        from .models.database import Vulnerability
        
        db = next(get_db_session())
        
        # CISA KEV API
        kev_url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
        
        async def fetch_kev():
            async with httpx.AsyncClient() as client:
                response = await client.get(kev_url, timeout=30)
                return response.json()
        
        import asyncio
        kev_data = asyncio.run(fetch_kev())
        
        updated_count = 0
        
        for vuln in kev_data.get('vulnerabilities', []):
            cve_id = vuln.get('cveID')
            if not cve_id:
                continue
            
            # 更新漏洞记录
            existing = db.query(Vulnerability).filter(
                Vulnerability.cve_id == cve_id
            ).first()
            
            if existing:
                existing.kev_listed = True
                updated_count += 1
        
        db.commit()
        
        return {
            'success': True,
            'updated_count': updated_count,
            'total_kev': len(kev_data.get('vulnerabilities', [])),
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise self.retry(exc=e, countdown=600)  # 10 分钟后重试


@celery_app.task(bind=True)
def process_notifications(self):
    """
    处理待发送的通知
    """
    try:
        from .models.database import Notification, CustomerVulnerability, Customer
        from .notifications.service import notification_service
        
        db = next(get_db_session())
        
        # 获取待处理的通知
        pending_notifications = db.query(Notification).filter(
            Notification.status == 'pending'
        ).limit(100).all()
        
        processed = 0
        failed = 0
        
        for notification in pending_notifications:
            try:
                # 获取客户信息
                customer = db.query(Customer).filter(
                    Customer.id == notification.customer_id
                ).first()
                
                if not customer:
                    notification.status = 'failed'
                    notification.error_message = '客户不存在'
                    failed += 1
                    continue
                
                # 根据渠道发送通知
                if notification.channel == 'email' and customer.email:
                    result = notification_service.send_email(
                        to_email=customer.email,
                        subject=notification.subject,
                        content=notification.content,
                        html=True
                    )
                elif notification.channel == 'sms' and customer.phone:
                    result = notification_service.send_sms(
                        phone=customer.phone,
                        content=notification.content
                    )
                else:
                    result = {'success': True, 'message': '跳过'}
                
                if result.get('success'):
                    notification.status = 'sent'
                    notification.sent_at = datetime.utcnow()
                    processed += 1
                else:
                    notification.status = 'failed'
                    notification.error_message = result.get('message')
                    failed += 1
                    
            except Exception as e:
                notification.status = 'failed'
                notification.error_message = str(e)
                failed += 1
        
        db.commit()
        
        return {
            'success': True,
            'processed': processed,
            'failed': failed,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise self.retry(exc=e, countdown=300)


@celery_app.task(bind=True)
def cleanup_old_data(self, days: int = 90):
    """
    清理过期数据
    
    Args:
        days: 保留最近 N 天的数据
    """
    try:
        from .models.database import Notification, NotificationLog
        
        db = next(get_db_session())
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # 清理旧的通知日志
        deleted_logs = db.query(NotificationLog).filter(
            NotificationLog.created_at < cutoff_date
        ).delete(synchronize_session=False)
        
        # 清理旧的通知记录（已发送的）
        deleted_notifications = db.query(Notification).filter(
            Notification.created_at < cutoff_date,
            Notification.status == 'sent'
        ).delete(synchronize_session=False)
        
        db.commit()
        
        return {
            'success': True,
            'deleted_logs': deleted_logs,
            'deleted_notifications': deleted_notifications,
            'cutoff_date': cutoff_date.isoformat(),
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise self.retry(exc=e, countdown=600)


@celery_app.task(bind=True)
def assess_customer_risks(self, customer_id: Optional[int] = None):
    """
    重新评估客户漏洞风险
    
    Args:
        customer_id: 客户 ID（可选，不传则评估所有客户）
    """
    try:
        from .models.database import Customer, CustomerVulnerability, Vulnerability
        from .ai.risk_assessment import risk_model
        
        db = next(get_db_session())
        
        # 获取客户
        if customer_id:
            customers = [db.query(Customer).filter(Customer.id == customer_id).first()]
        else:
            customers = db.query(Customer).all()
        
        reassessed = 0
        
        for customer in customers:
            if not customer:
                continue
            
            # 获取客户的漏洞关联
            cv_list = db.query(CustomerVulnerability).filter(
                CustomerVulnerability.customer_id == customer.id,
                CustomerVulnerability.status.in_(['pending', 'notified'])
            ).all()
            
            for cv in cv_list:
                vuln = db.query(Vulnerability).filter(
                    Vulnerability.id == cv.vulnerability_id
                ).first()
                
                if not vuln:
                    continue
                
                # 重新评估风险
                assessment = risk_model.calculate_risk_score(
                    cvss_score=vuln.cvss_score or 5.0,
                    industry=customer.industry or '其他',
                    scale=customer.scale or 'medium',
                    cwe_id=vuln.cwe_id,
                    exploit_available=vuln.exploit_available,
                    kev_listed=vuln.kev_listed,
                    patch_available=vuln.patch_available
                )
                
                # 更新风险评分
                cv.risk_score = assessment['risk_score']
                cv.priority = assessment['priority']
                
                # 如果风险升级，标记为需要重新通知
                if assessment['priority'] >= 4 and cv.status == 'pending':
                    cv.status = 'notified'  # 触发重新通知
                
                reassessed += 1
        
        db.commit()
        
        return {
            'success': True,
            'reassessed_count': reassessed,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise self.retry(exc=e, countdown=300)


# 手动触发任务的辅助函数
def trigger_sync_vulns(severity='critical', limit=50):
    """手动触发漏洞同步"""
    task = sync_vulnerabilities.delay(severity=severity, limit=limit)
    return {'task_id': task.id, 'status': 'queued'}


def trigger_kev_sync():
    """手动触发 KEV 同步"""
    task = sync_kev_list.delay()
    return {'task_id': task.id, 'status': 'queued'}


def trigger_risk_assess(customer_id=None):
    """手动触发风险评估"""
    task = assess_customer_risks.delay(customer_id=customer_id)
    return {'task_id': task.id, 'status': 'queued'}
