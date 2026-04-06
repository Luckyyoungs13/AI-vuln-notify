"""
通知服务模块
支持邮件、短信、应用内通知等多种渠道
"""
import smtplib
import httpx
import asyncio
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, List, Optional
from ..core.config import settings


class NotificationService:
    """通知服务"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        
        # 短信配置
        self.sms_key_id = settings.SMS_ACCESS_KEY_ID
        self.sms_key_secret = settings.SMS_ACCESS_KEY_SECRET
        self.sms_sign = settings.SMS_SIGN_NAME
        
        # 企业微信配置
        self.wecom_webhook = getattr(settings, 'WECOM_WEBHOOK_URL', None)
        self.wecom_secret = getattr(settings, 'WECOM_SECRET', None)
        
        # 钉钉配置
        self.dingtalk_webhook = getattr(settings, 'DINGTALK_WEBHOOK_URL', None)
        self.dingtalk_secret = getattr(settings, 'DINGTALK_SECRET', None)
        
        # Slack 配置
        self.slack_webhook = getattr(settings, 'SLACK_WEBHOOK_URL', None)
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        content: str,
        html: bool = True
    ) -> Dict:
        """
        发送邮件通知
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            content: 邮件内容
            html: 是否为 HTML 格式
        
        Returns:
            发送结果
        """
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            
            # 添加内容
            if html:
                msg.attach(MIMEText(content, "html", "utf-8"))
            else:
                msg.attach(MIMEText(content, "plain", "utf-8"))
            
            # 发送邮件
            if settings.DEBUG and not self.smtp_user:
                # 调试模式：模拟发送
                return {
                    "success": True,
                    "message": f"[DEBUG] 邮件已发送至 {to_email}",
                    "channel": "email"
                }
            
            # 实际发送
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self._send_smtp,
                to_email,
                msg.as_string()
            )
            
            return {
                "success": True,
                "message": f"邮件已发送至 {to_email}",
                "channel": "email",
                "sent_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"邮件发送失败：{str(e)}",
                "channel": "email"
            }
    
    def _send_smtp(self, to_email: str, message: str):
        """SMTP 发送"""
        server = smtplib.SMTP(self.smtp_host, self.smtp_port)
        server.starttls()
        server.login(self.smtp_user, self.smtp_password)
        server.sendmail(self.from_email, to_email, message)
        server.quit()
    
    async def send_sms(
        self,
        phone: str,
        content: str,
        template_params: Optional[Dict] = None
    ) -> Dict:
        """
        发送短信通知
        
        Args:
            phone: 手机号
            content: 短信内容
            template_params: 模板参数
        
        Returns:
            发送结果
        """
        try:
            if settings.DEBUG and not self.sms_key_id:
                # 调试模式：模拟发送
                return {
                    "success": True,
                    "message": f"[DEBUG] 短信已发送至 {phone}: {content[:50]}...",
                    "channel": "sms"
                }
            
            # 阿里云短信 API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://dysmsapi.aliyuncs.com/",
                    params={
                        "Action": "SendSms",
                        "PhoneNumbers": phone,
                        "SignName": self.sms_sign,
                        "TemplateCode": "SMS_123456789",  # 需替换为实际模板
                        "TemplateParam": json.dumps(template_params or {}),
                        "AccessKeyId": self.sms_key_id,
                        "Format": "JSON",
                        "SignatureMethod": "HMAC-SHA1",
                        "Timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "Version": "2017-05-25"
                    }
                )
                result = response.json()
                
                if result.get("Code") == "OK":
                    return {
                        "success": True,
                        "message": f"短信已发送至 {phone}",
                        "channel": "sms",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"短信发送失败：{result.get('Message')}",
                        "channel": "sms"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"短信发送异常：{str(e)}",
                "channel": "sms"
            }
    
    async def send_in_app(
        self,
        customer_id: int,
        title: str,
        content: str,
        priority: int,
        vuln_id: Optional[int] = None
    ) -> Dict:
        """
        发送应用内通知（存储到数据库）
        
        Args:
            customer_id: 客户 ID
            title: 通知标题
            content: 通知内容
            priority: 优先级
            vuln_id: 关联漏洞 ID
        
        Returns:
            发送结果
        """
        try:
            # 实际应用中这里会写入数据库
            # 由于我们还没有完整的 DB 会话，这里返回模拟结果
            return {
                "success": True,
                "message": f"应用内通知已创建",
                "channel": "in_app",
                "customer_id": customer_id,
                "created_at": datetime.utcnow().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"应用内通知创建失败：{str(e)}",
                "channel": "in_app"
            }
    
    async def send_webhook(
        self,
        webhook_url: str,
        payload: Dict,
        secret: Optional[str] = None
    ) -> Dict:
        """
        发送 Webhook 回调通知
        
        Args:
            webhook_url: 回调 URL
            payload: 载荷数据
            secret: 签名密钥
        
        Returns:
            发送结果
        """
        try:
            headers = {"Content-Type": "application/json"}
            
            # 添加签名
            if secret:
                import hmac
                import hashlib
                import time
                
                timestamp = str(int(time.time()))
                signature = hmac.new(
                    secret.encode(),
                    f"{timestamp}.{json.dumps(payload)}".encode(),
                    hashlib.sha256
                ).hexdigest()
                
                headers["X-Signature"] = f"sha256={signature}"
                headers["X-Timestamp"] = timestamp
            
            async with httpx.AsyncClient() as client:
                response = await client.post(webhook_url, json=payload, headers=headers, timeout=30)
                
                if response.status_code in [200, 201, 204]:
                    return {
                        "success": True,
                        "message": "Webhook 调用成功",
                        "channel": "webhook",
                        "status_code": response.status_code
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Webhook 调用失败：{response.status_code}",
                        "channel": "webhook"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"Webhook 调用异常：{str(e)}",
                "channel": "webhook"
            }
    
    def generate_email_template(
        self,
        customer_name: str,
        vuln_title: str,
        severity: str,
        risk_score: float,
        recommendation: str,
        fix_suggestion: str,
        vuln_link: str = ""
    ) -> str:
        """生成 HTML 邮件模板"""
        
        severity_colors = {
            "critical": "#dc3545",
            "high": "#fd7e14",
            "medium": "#ffc107",
            "low": "#28a745"
        }
        
        color = severity_colors.get(severity, "#6c757d")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
        .content {{ background: #f8f9fa; padding: 20px; border-radius: 0 0 8px 8px; }}
        .severity-badge {{ display: inline-block; padding: 4px 12px; border-radius: 4px; color: white; font-weight: bold; background: {color}; }}
        .risk-score {{ font-size: 24px; font-weight: bold; color: {color}; }}
        .section {{ margin: 20px 0; padding: 15px; background: white; border-radius: 8px; }}
        .btn {{ display: inline-block; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 4px; }}
        .footer {{ margin-top: 20px; padding-top: 20px; border-top: 1px solid #dee2e6; font-size: 12px; color: #6c757d; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔒 安全漏洞通知</h1>
            <p>尊敬的 {customer_name}，发现新的安全漏洞需要您关注</p>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>{vuln_title}</h2>
                <p>
                    <span class="severity-badge">{severity.upper()}</span>
                    <span style="margin-left: 10px;">风险评分：<span class="risk-score">{risk_score}</span>/100</span>
                </p>
            </div>
            
            <div class="section">
                <h3>📋 处理建议</h3>
                <p>{recommendation}</p>
            </div>
            
            <div class="section">
                <h3>🔧 修复方案</h3>
                <pre style="background: #f1f3f4; padding: 15px; border-radius: 4px; overflow-x: auto;">{fix_suggestion}</pre>
            </div>
            
            {f'<div class="section"><h3>📖 详细信息</h3><p><a href="{vuln_link}" target="_blank">查看漏洞详情</a></p></div>' if vuln_link else ''}
            
            <div class="footer">
                <p>此邮件由 AI 漏洞通知工具自动发送，请勿回复。</p>
                <p>如有问题请联系安全团队。</p>
            </div>
        </div>
    </div>
</body>
</html>
        """
        return html.strip()
    
    async def send_wecom(
        self,
        content: str,
        markdown: bool = False
    ) -> Dict:
        """发送企业微信通知"""
        try:
            if not self.wecom_webhook:
                return {
                    "success": False,
                    "message": "企业微信 Webhook 未配置",
                    "channel": "wecom"
                }
            
            from .wecom import WeComNotificationService
            service = WeComNotificationService(self.wecom_webhook, self.wecom_secret)
            
            if markdown:
                return await service.send_markdown(content)
            else:
                return await service.send_text(content)
                
        except Exception as e:
            return {
                "success": False,
                "message": f"企业微信发送异常：{str(e)}",
                "channel": "wecom"
            }
    
    async def send_dingtalk(
        self,
        content: str,
        markdown: bool = False
    ) -> Dict:
        """发送钉钉通知"""
        try:
            if not self.dingtalk_webhook:
                return {
                    "success": False,
                    "message": "钉钉 Webhook 未配置",
                    "channel": "dingtalk"
                }
            
            from .dingtalk import DingTalkNotificationService
            service = DingTalkNotificationService(self.dingtalk_webhook, self.dingtalk_secret)
            
            if markdown:
                return await service.send_markdown("安全漏洞通知", content)
            else:
                return await service.send_text(content)
                
        except Exception as e:
            return {
                "success": False,
                "message": f"钉钉发送异常：{str(e)}",
                "channel": "dingtalk"
            }
    
    async def send_slack(
        self,
        text: str,
        blocks: Optional[List[Dict]] = None
    ) -> Dict:
        """发送 Slack 通知"""
        try:
            if not self.slack_webhook:
                return {
                    "success": False,
                    "message": "Slack Webhook 未配置",
                    "channel": "slack"
                }
            
            from .slack import SlackNotificationService
            service = SlackNotificationService(self.slack_webhook)
            
            if blocks:
                return await service.send_block_kit(blocks)
            else:
                return await service.send_text(text)
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Slack 发送异常：{str(e)}",
                "channel": "slack"
            }


# 全局服务实例
notification_service = NotificationService()
