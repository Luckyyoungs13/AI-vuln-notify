"""
API 路由 - 定时任务管理
"""
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional
from ..models.database import get_db
from ..tasks import (
    sync_vulnerabilities,
    sync_kev_list,
    process_notifications,
    cleanup_old_data,
    assess_customer_risks
)

router = APIRouter(prefix="/api/tasks", tags=["定时任务管理"])


@router.post("/sync-vulnerabilities", summary="同步漏洞数据")
async def trigger_sync_vulnerabilities(
    severity: Optional[str] = Body(None, embed=True),
    keyword: Optional[str] = Body(None, embed=True),
    days_back: int = Body(7, ge=1, le=365, embed=True),
    limit: int = Body(100, ge=1, le=1000, embed=True)
):
    """
    手动触发漏洞数据同步
    
    - **severity**: 严重性级别 (critical/high/medium/low)
    - **keyword**: 搜索关键词
    - **days_back**: 同步最近 N 天的漏洞
    - **limit**: 同步数量限制
    """
    try:
        task = sync_vulnerabilities.delay(
            severity=severity,
            keyword=keyword,
            days_back=days_back,
            limit=limit
        )
        return {
            "success": True,
            "message": "漏洞同步任务已加入队列",
            "task_id": task.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务提交失败：{str(e)}")


@router.post("/sync-kev", summary="同步 CISA KEV 清单")
async def trigger_sync_kev():
    """手动触发 CISA KEV 清单同步"""
    try:
        task = sync_kev_list.delay()
        return {
            "success": True,
            "message": "KEV 同步任务已加入队列",
            "task_id": task.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务提交失败：{str(e)}")


@router.post("/assess-risks", summary="重新评估风险")
async def trigger_risk_assessment(
    customer_id: Optional[int] = Body(None, embed=True)
):
    """
    重新评估客户漏洞风险
    
    - **customer_id**: 客户 ID（可选，不传则评估所有客户）
    """
    try:
        task = assess_customer_risks.delay(customer_id=customer_id)
        return {
            "success": True,
            "message": "风险评估任务已加入队列",
            "task_id": task.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务提交失败：{str(e)}")


@router.post("/process-notifications", summary="处理待发送通知")
async def trigger_process_notifications():
    """手动触发待发送通知处理"""
    try:
        task = process_notifications.delay()
        return {
            "success": True,
            "message": "通知处理任务已加入队列",
            "task_id": task.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务提交失败：{str(e)}")


@router.post("/cleanup-data", summary="清理过期数据")
async def trigger_cleanup_data(
    days: int = Body(90, ge=1, le=365, embed=True)
):
    """
    清理过期数据
    
    - **days**: 保留最近 N 天的数据
    """
    try:
        task = cleanup_old_data.delay(days=days)
        return {
            "success": True,
            "message": f"数据清理任务已加入队列（保留{days}天）",
            "task_id": task.id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务提交失败：{str(e)}")


@router.get("/task-status/{task_id}", summary="查询任务状态")
async def get_task_status(task_id: str):
    """查询 Celery 任务状态"""
    try:
        from celery.result import AsyncResult
        from .celery_config import celery_app
        
        task_result = AsyncResult(task_id, app=celery_app)
        
        return {
            "success": True,
            "task_id": task_id,
            "status": task_result.status,
            "result": task_result.result if task_result.ready() else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")
