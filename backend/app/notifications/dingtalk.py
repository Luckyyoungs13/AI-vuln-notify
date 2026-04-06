"""
钉钉通知服务
"""
import httpx
import hmac
import hashlib
import base64
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional


class DingTalkNotificationService:
    """钉钉通知服务"""
    
    def __init__(self, webhook_url: str, secret: Optional[str] = None):
        """
        初始化钉钉通知服务
        
        Args:
            webhook_url: 钉钉机器人 Webhook URL
            secret: 加签密钥（可选）
        """
        self.webhook_url = webhook_url
        self.secret = secret
    
    def _generate_signature(self) -> str:
        """生成签名"""
        if not self.secret:
            return ""
        
        timestamp = str(round(time.time() * 1000))
        secret_enc = self.secret.encode('utf-8')
        string_to_sign = f"{timestamp}\n{self.secret}"
        string_to_sign_enc = string_to_sign.encode('utf-8')
        
        hmac_code = hmac.new(
            secret_enc,
            string_to_sign_enc,
            digestmod=hashlib.sha256
        ).digest()
        
        signature = urllib.parse.quote_plus(base64.b64encode(hmac_code))
        return f"&timestamp={timestamp}&sign={signature}"
    
    async def send_text(
        self,
        content: str,
        at_mobiles: Optional[List[str]] = None,
        at_user_ids: Optional[List[str]] = None,
        is_at_all: bool = False
    ) -> Dict:
        """
        发送文本消息
        
        Args:
            content: 消息内容
            at_mobiles: 要@的手机号列表
            at_user_ids: 要@的用户 ID 列表
            is_at_all: 是否@所有人
        """
        try:
            import time
            
            webhook = self.webhook_url
            if self.secret:
                webhook += self._generate_signature()
            
            payload = {
                "msgtype": "text",
                "text": {
                    "content": content
                },
                "at": {
                    "atMobiles": at_mobiles or [],
                    "atUserIds": at_user_ids or [],
                    "isAtAll": is_at_all
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    return {
                        "success": True,
                        "message": "钉钉消息发送成功",
                        "channel": "dingtalk",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"钉钉发送失败：{result.get('errmsg')}",
                        "channel": "dingtalk"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"钉钉发送异常：{str(e)}",
                "channel": "dingtalk"
            }
    
    async def send_markdown(self, title: str, content: str) -> Dict:
        """
        发送 Markdown 消息
        
        Args:
            title: 消息标题
            content: Markdown 格式内容
        """
        try:
            import time
            
            webhook = self.webhook_url
            if self.secret:
                webhook += self._generate_signature()
            
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": title,
                    "text": content
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                result = response.json()
                
                if result.get("errcode") == 0:
                    return {
                        "success": True,
                        "message": "钉钉 Markdown 消息发送成功",
                        "channel": "dingtalk",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"钉钉发送失败：{result.get('errmsg')}",
                        "channel": "dingtalk"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"钉钉发送异常：{str(e)}",
                "channel": "dingtalk"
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
        """
        severity_colors = {
            "critical": "#FF0000",
            "high": "#FF8C00",
            "medium": "#FFD700",
            "low": "#008000"
        }
        
        color = severity_colors.get(severity.lower(), "#808080")
        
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
        
        return await self.send_markdown(f"安全漏洞通知：{cve_id}", markdown)


# 工厂函数
def create_dingtalk_service(webhook_url: str, secret: Optional[str] = None) -> DingTalkNotificationService:
    """创建钉钉通知服务实例"""
    return DingTalkNotificationService(webhook_url, secret)
