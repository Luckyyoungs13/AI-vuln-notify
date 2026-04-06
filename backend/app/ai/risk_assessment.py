"""
AI 风险评估模块
基于 CVSS、客户特征、威胁情报等因素计算漏洞风险评分
"""
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import json
import os

# 行业风险权重
INDUSTRY_RISK_WEIGHTS = {
    "金融": 1.5,
    "医疗": 1.4,
    "能源": 1.4,
    "政府": 1.3,
    "电信": 1.3,
    "互联网": 1.2,
    "制造": 1.1,
    "零售": 1.0,
    "教育": 1.0,
    "其他": 1.0
}

# 规模权重
SCALE_WEIGHTS = {
    "large": 1.3,
    "medium": 1.1,
    "small": 1.0
}

# 漏洞类型风险权重
CWE_RISK_WEIGHTS = {
    "CWE-89": 1.5,   # SQL 注入
    "CWE-79": 1.4,   # XSS
    "CWE-119": 1.4,  # 缓冲区溢出
    "CWE-20": 1.3,   # 输入验证
    "CWE-287": 1.3,  # 认证
    "CWE-352": 1.2,  # CSRF
    "CWE-200": 1.2,  # 信息泄露
    "default": 1.0
}


class RiskAssessmentModel:
    """漏洞风险评估模型"""
    
    def __init__(self):
        self.model_path = "./models"
        os.makedirs(self.model_path, exist_ok=True)
    
    def calculate_risk_score(
        self,
        cvss_score: float,
        industry: str,
        scale: str,
        cwe_id: Optional[str],
        exploit_available: bool,
        kev_listed: bool,
        patch_available: bool,
        tech_stack_match: float = 1.0,
        historical_response_rate: float = 0.5
    ) -> Dict:
        """
        计算漏洞风险评分
        
        Args:
            cvss_score: CVSS 基础分数 (0-10)
            industry: 客户行业
            scale: 客户规模
            cwe_id: CWE ID
            exploit_available: 是否有公开利用代码
            kev_listed: 是否在 CISA KEV 清单
            patch_available: 是否有可用补丁
            tech_stack_match: 技术栈匹配度 (0-1)
            historical_response_rate: 历史响应率 (0-1)
        
        Returns:
            包含风险评分和详细分析的字典
        """
        # 基础风险分数 (基于 CVSS)
        base_score = cvss_score * 10  # 转换为 0-100
        
        # 行业权重
        industry_weight = INDUSTRY_RISK_WEIGHTS.get(industry, 1.0)
        
        # 规模权重
        scale_weight = SCALE_WEIGHTS.get(scale, 1.0)
        
        # CWE 权重
        cwe_weight = CWE_RISK_WEIGHTS.get(cwe_id, CWE_RISK_WEIGHTS["default"])
        
        # 威胁情报因子
        threat_factor = 1.0
        if kev_listed:
            threat_factor += 0.3  # CISA KEV 清单 +30%
        if exploit_available:
            threat_factor += 0.2  # 有利用代码 +20%
        
        # 补丁因子 (无补丁时风险更高)
        patch_factor = 1.0 if patch_available else 1.2
        
        # 技术栈匹配度
        stack_factor = tech_stack_match
        
        # 历史响应因子 (响应率低则提高优先级)
        response_factor = 1.0 + (1.0 - historical_response_rate) * 0.3
        
        # 计算最终风险分数
        risk_score = (
            base_score * 
            industry_weight * 
            scale_weight * 
            cwe_weight * 
            threat_factor * 
            patch_factor * 
            stack_factor * 
            response_factor
        )
        
        # 归一化到 0-100
        risk_score = min(100, max(0, risk_score))
        
        # 计算优先级 (1-5)
        priority = self._calculate_priority(risk_score, kev_listed, exploit_available)
        
        # 严重性等级
        severity = self._calculate_severity(risk_score)
        
        return {
            "risk_score": round(risk_score, 2),
            "priority": priority,
            "severity": severity,
            "factors": {
                "cvss_base": base_score,
                "industry_weight": industry_weight,
                "scale_weight": scale_weight,
                "cwe_weight": cwe_weight,
                "threat_factor": threat_factor,
                "patch_factor": patch_factor,
                "stack_factor": stack_factor,
                "response_factor": response_factor
            },
            "recommendation": self._get_recommendation(priority, severity, patch_available)
        }
    
    def _calculate_priority(self, risk_score: float, kev_listed: bool, exploit_available: bool) -> int:
        """计算优先级 (1-5, 5 为最高)"""
        if kev_listed or (exploit_available and risk_score >= 80):
            return 5
        elif risk_score >= 70:
            return 4
        elif risk_score >= 50:
            return 3
        elif risk_score >= 30:
            return 2
        else:
            return 1
    
    def _calculate_severity(self, risk_score: float) -> str:
        """计算严重性等级"""
        if risk_score >= 80:
            return "critical"
        elif risk_score >= 60:
            return "high"
        elif risk_score >= 40:
            return "medium"
        else:
            return "low"
    
    def _get_recommendation(self, priority: int, severity: str, patch_available: bool) -> str:
        """生成处理建议"""
        if priority == 5:
            return "【紧急】立即处理！该漏洞正在被主动利用，请优先安排修复。"
        elif priority == 4:
            return "【高危】请尽快处理，建议在 24-48 小时内完成修复。"
        elif priority == 3:
            return "【中危】建议在下次维护窗口安排修复。"
        elif priority == 2:
            return "【低危】可安排在常规维护周期处理。"
        else:
            return "【提示】风险较低，可根据实际情况安排处理。"
    
    def batch_assess(
        self,
        vulnerabilities: List[Dict],
        customer: Dict
    ) -> List[Dict]:
        """
        批量评估漏洞风险
        
        Args:
            vulnerabilities: 漏洞列表
            customer: 客户信息
        
        Returns:
            带风险评分的漏洞列表
        """
        results = []
        for vuln in vulnerabilities:
            assessment = self.calculate_risk_score(
                cvss_score=vuln.get("cvss_score", 5.0),
                industry=customer.get("industry", "其他"),
                scale=customer.get("scale", "medium"),
                cwe_id=vuln.get("cwe_id"),
                exploit_available=vuln.get("exploit_available", False),
                kev_listed=vuln.get("kev_listed", False),
                patch_available=vuln.get("patch_available", False),
                tech_stack_match=vuln.get("tech_stack_match", 1.0),
                historical_response_rate=customer.get("historical_response_rate", 0.5)
            )
            results.append({
                **vuln,
                "risk_assessment": assessment
            })
        
        # 按风险评分排序
        results.sort(key=lambda x: x["risk_assessment"]["risk_score"], reverse=True)
        return results


# 全局模型实例
risk_model = RiskAssessmentModel()
