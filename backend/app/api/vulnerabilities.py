"""
API 路由 - 漏洞管理
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.database import Vulnerability, CustomerVulnerability, get_db
from ..services.vulnerability_data import vuln_data_service
from ..ai.risk_assessment import risk_model
from datetime import datetime

router = APIRouter(prefix="/api/vulnerabilities", tags=["漏洞管理"])


@router.get("/list", summary="获取漏洞列表")
async def list_vulnerabilities(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    severity: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取漏洞列表，支持分页和筛选"""
    try:
        query = db.query(Vulnerability)
        
        if severity:
            query = query.filter(Vulnerability.severity == severity)
        
        if keyword:
            query = query.filter(
                (Vulnerability.cve_id.contains(keyword.upper())) |
                (Vulnerability.title.contains(keyword))
            )
        
        total = query.count()
        vulnerabilities = query.order_by(
            Vulnerability.published_date.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return {
            "success": True,
            "data": [
                {
                    "id": v.id,
                    "cve_id": v.cve_id,
                    "title": v.title,
                    "cvss_score": v.cvss_score,
                    "severity": v.severity,
                    "published_date": v.published_date.isoformat() if v.published_date else None,
                    "exploit_available": v.exploit_available,
                    "patch_available": v.patch_available
                }
                for v in vulnerabilities
            ],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "pages": (total + page_size - 1) // page_size
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{cve_id}", summary="获取漏洞详情")
async def get_vulnerability(cve_id: str, db: Session = Depends(get_db)):
    """获取单个漏洞详情"""
    vuln = db.query(Vulnerability).filter(
        Vulnerability.cve_id == cve_id.upper()
    ).first()
    
    if not vuln:
        # 尝试从外部 API 获取
        vuln_data = await vuln_data_service.fetch_cve_details(cve_id.upper())
        if vuln_data:
            return {"success": True, "data": vuln_data}
        raise HTTPException(status_code=404, detail="漏洞不存在")
    
    return {
        "success": True,
        "data": {
            "id": vuln.id,
            "cve_id": vuln.cve_id,
            "title": vuln.title,
            "description": vuln.description,
            "cvss_score": vuln.cvss_score,
            "cvss_vector": vuln.cvss_vector,
            "severity": vuln.severity,
            "cwe_id": vuln.cwe_id,
            "affected_products": vuln.affected_products,
            "published_date": vuln.published_date.isoformat() if vuln.published_date else None,
            "references": vuln.references,
            "exploit_available": vuln.exploit_available,
            "kev_listed": vuln.kev_listed,
            "patch_available": vuln.patch_available,
            "patch_info": vuln.patch_info,
            "fix_suggestion": vuln.fix_suggestion
        }
    }


@router.post("/sync", summary="同步漏洞数据")
async def sync_vulnerabilities(
    request_data: dict = {},
    db: Session = Depends(get_db)
):
    """
    同步漏洞数据
    
    - 如果提供 cve_ids，同步指定的 CVE
    - 如果提供 keyword，搜索相关漏洞
    """
    cve_ids = request_data.get("cve_ids")
    keyword = request_data.get("keyword")
    
    synced = []
    
    if cve_ids:
        for cve_id in cve_ids:
            # 检查是否已存在
            existing = db.query(Vulnerability).filter(
                Vulnerability.cve_id == cve_id.upper()
            ).first()
            
            if existing:
                # 已存在，跳过
                synced.append(cve_id)
                continue
            
            # 尝试从外部 API 获取
            vuln_data = await vuln_data_service.fetch_cve_details(cve_id)
            
            if vuln_data and vuln_data.get("cve_id"):
                # 保存到数据库
                vuln = Vulnerability(
                    cve_id=vuln_data["cve_id"],
                    title=vuln_data.get("title", cve_id),
                    description=vuln_data.get("description", ""),
                    cvss_score=vuln_data.get("cvss_score", 5.0),
                    severity=vuln_data.get("severity", "medium"),
                    cwe_id=vuln_data.get("cwe_id", ""),
                    published_date=vuln_data.get("published_date")
                )
                db.add(vuln)
                synced.append(cve_id)
            else:
                # 外部 API 失败，创建基本记录（生成更合理的标题）
                vuln = Vulnerability(
                    cve_id=cve_id.upper(),
                    title=f"漏洞 {cve_id.upper()}（待完善详细信息）",
                    description=f"漏洞 {cve_id.upper()} 的基本信息。建议从 NVD 或其他安全数据库获取详细数据。",
                    cvss_score=5.0,
                    severity="medium"
                )
                db.add(vuln)
                synced.append(cve_id)
    
    elif keyword:
        vulns = await vuln_data_service.search_vulnerabilities(keyword)
        for vuln_data in vulns:
            if not vuln_data or not vuln_data.get("cve_id"):
                continue
            existing = db.query(Vulnerability).filter(
                Vulnerability.cve_id == vuln_data.get("cve_id")
            ).first()
            if not existing:
                vuln = Vulnerability(
                    cve_id=vuln_data["cve_id"],
                    title=vuln_data.get("title", vuln_data["cve_id"]),
                    description=vuln_data.get("description", ""),
                    cvss_score=vuln_data.get("cvss_score", 5.0),
                    severity=vuln_data.get("severity", "medium")
                )
                db.add(vuln)
                synced.append(vuln_data["cve_id"])
    
    db.commit()
    
    return {
        "success": True,
        "message": f"成功同步 {len(synced)} 个漏洞",
        "synced": synced
    }


@router.post("/create", summary="创建漏洞记录")
async def create_vulnerability(
    vuln_data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """手动创建漏洞记录（用于演示）"""
    try:
        # 检查是否已存在
        existing = db.query(Vulnerability).filter(
            Vulnerability.cve_id == vuln_data.get("cve_id", "").upper()
        ).first()
        if existing:
            return {
                "success": False,
                "message": "漏洞已存在",
                "data": {"id": existing.id, "cve_id": existing.cve_id}
            }
        
        vuln = Vulnerability(
            cve_id=vuln_data.get("cve_id", "").upper(),
            title=vuln_data.get("title", ""),
            description=vuln_data.get("description", ""),
            cvss_score=vuln_data.get("cvss_score", 5.0),
            severity=vuln_data.get("severity", "medium"),
            cwe_id=vuln_data.get("cwe_id", ""),
            affected_products=vuln_data.get("affected_products", []),
            exploit_available=vuln_data.get("exploit_available", False),
            kev_listed=vuln_data.get("kev_listed", False),
            patch_available=vuln_data.get("patch_available", True),
            fix_suggestion=vuln_data.get("fix_suggestion", "")
        )
        
        db.add(vuln)
        db.commit()
        db.refresh(vuln)
        
        return {
            "success": True,
            "message": "漏洞创建成功",
            "data": {
                "id": vuln.id,
                "cve_id": vuln.cve_id,
                "title": vuln.title,
                "cvss_score": vuln.cvss_score,
                "severity": vuln.severity
            }
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"创建失败：{str(e)}"
        }


@router.post("/assess", summary="AI 风险评估")
async def assess_vulnerability(
    cve_id: str,
    customer_id: int,
    db: Session = Depends(get_db)
):
    """对指定客户的漏洞进行 AI 风险评估"""
    # 获取漏洞
    vuln = db.query(Vulnerability).filter(
        Vulnerability.cve_id == cve_id.upper()
    ).first()
    if not vuln:
        raise HTTPException(status_code=404, detail="漏洞不存在")
    
    # 获取客户
    customer = db.query(CustomerVulnerability).filter(
        CustomerVulnerability.customer_id == customer_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    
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
    
    return {
        "success": True,
        "data": {
            "cve_id": vuln.cve_id,
            "customer_id": customer_id,
            "assessment": assessment
        }
    }
