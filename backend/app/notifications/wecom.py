"""
企业微信通知服务
"""
import httpx
import hmac
import hashlib
import time
from datetime import datetime
from typing import Dict, List, Optional


class WeComNotificationService:
    """企业微信通知服务"""
    
    def __init__(self, webhook_url: str, secret: Optional[str] = None):
        """
        初始化企业微信通知服务
        
        Args:
            webhook_url: 企业微信机器人 Webhook URL
            secret: 加签密钥（可选）
        """
        self.webhook_url = webhook_url
        self.secret = secret
    
    def _generate_signature(self, timestamp: str) -> str:
        """生成签名"""
        if not self.secret:
            return ""
        
        string_to_sign = f"{timestamp}\n{self.secret}"
        hmac_code = hmac.new(
            string_to_sign.encode(),
            digestmod=hashlib.sha256
        ).digest()
        
        signature = hmac_code.hexdigest()
        return signature
    
    async def send_text(
        self,
        content: str,
        mentioned_list: Optional[List[str]] = None,
        mentioned_mobile_list: Optional[List[str]] = None
    ) -> Dict:
        """
        发送文本消息
        
        Args:
            content: 消息内容
            mentioned_list: 要@的用户 ID 列表
            mentioned_mobile_list: 要@的手机号列表
        """
        try:
            timestamp = str(int(time.time() * 1000))
            signature = self._generate_signature(timestamp)
            
            headers = {"Content-Type": "application/json"}
            if signature:
                headers["X-Signature"] = signature
                headers["X-Timestamp"] = timestamp
            
            payload = {
                "msgtype": "text",
                "text": {
                    "content": content,
                    "mentioned_list": mentioned_list or [],
                    "mentioned_mobile_list": mentioned_mobile_list or []
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    return {
                        "success": True,
                        "message": "企业微信消息发送成功",
                        "channel": "wecom",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"企业微信发送失败：{result.get('errmsg')}",
                        "channel": "wecom"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"企业微信发送异常：{str(e)}",
                "channel": "wecom"
            }
    
    async def send_markdown(self, content: str) -> Dict:
        """
        发送 Markdown 消息
        
        Args:
            content: Markdown 格式内容
        """
        try:
            timestamp = str(int(time.time() * 1000))
            signature = self._generate_signature(timestamp)
            
            headers = {"Content-Type": "application/json"}
            if signature:
                headers["X-Signature"] = signature
            
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "content": content
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    return {
                        "success": True,
                        "message": "企业微信 Markdown 消息发送成功",
                        "channel": "wecom",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"企业微信发送失败：{result.get('errmsg')}",
                        "channel": "wecom"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"企业微信发送异常：{str(e)}",
                "channel": "wecom"
            }
    
    async def send_vuln_notification(
        self,
        cve_id: str,
        title: str,
        severity: str,
        risk_score: float,
        recommendation: str,
        fix_suggestion: str,
        link: str = ""
    ) -> Dict:
        """
        发送漏洞通知（Markdown 格式）
        
        Args:
            cve_id: CVE 编号
            title: 漏洞标题
            severity: 严重性
            risk_score: 风险评分
            recommendation: 处理建议
            fix_suggestion: 修复方案
            link: 详情链接
        """
        severity_colors = {
            "critical": "#dc3545",
            "high": "#fd7e14",
            "medium": "#ffc107",
            "low": "#28a745"
        }
        
        color = severity_colors.get(severity.lower(), "#6c757d")
        
        markdown = f"""## 🔒 安全漏洞通知

**漏洞编号**: {cve_id}
**漏洞标题**: {title}

---

### 📊 风险评估
- **严重性**: <font color="{color}">{severity.upper()}</font>
- **风险评分**: <font color="{color}">{risk_score}/100</font>

### 💡 处理建议
{recommendation}

### 🔧 修复方案
{fix_suggestion}

{f"**[查看详情]({link})**" if link else ""}

---
> 此消息由 AI 漏洞通知工具自动发送
"""
        
        return await self.send_markdown(markdown)


# 工厂函数
def create_wecom_service(webhook_url: str, secret: Optional[str] = None) -> WeComNotificationService:
    """创建企业微信通知服务实例"""
    return WeComNotificationService(webhook_url, secret)
