"""
Slack 通知服务
"""
import httpx
from datetime import datetime
from typing import Dict, List, Optional


class SlackNotificationService:
    """Slack 通知服务"""
    
    def __init__(self, webhook_url: str):
        """
        初始化 Slack 通知服务
        
        Args:
            webhook_url: Slack Incoming Webhook URL
        """
        self.webhook_url = webhook_url
    
    async def send_text(
        self,
        text: str,
        channel: Optional[str] = None,
        username: str = "漏洞通知机器人",
        icon_emoji: str = ":lock:"
    ) -> Dict:
        """
        发送文本消息
        
        Args:
            text: 消息内容
            channel: 频道（可选，覆盖 Webhook 默认频道）
            username: 用户名
            icon_emoji: 表情图标
        """
        try:
            payload = {
                "text": text,
                "username": username,
                "icon_emoji": icon_emoji
            }
            
            if channel:
                payload["channel"] = channel
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                if response.status_code == 200 and response.text == "ok":
                    return {
                        "success": True,
                        "message": "Slack 消息发送成功",
                        "channel": "slack",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Slack 发送失败：{response.text}",
                        "channel": "slack"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"Slack 发送异常：{str(e)}",
                "channel": "slack"
            }
    
    async def send_block_kit(
        self,
        blocks: List[Dict],
        channel: Optional[str] = None,
        username: str = "漏洞通知机器人",
        icon_emoji: str = ":lock:"
    ) -> Dict:
        """
        发送 Block Kit 消息（富文本）
        
        Args:
            blocks: Block Kit 块列表
            channel: 频道
            username: 用户名
            icon_emoji: 表情图标
        """
        try:
            payload = {
                "blocks": blocks,
                "username": username,
                "icon_emoji": icon_emoji
            }
            
            if channel:
                payload["channel"] = channel
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                
                if response.status_code == 200 and response.text == "ok":
                    return {
                        "success": True,
                        "message": "Slack Block Kit 消息发送成功",
                        "channel": "slack",
                        "sent_at": datetime.utcnow().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "message": f"Slack 发送失败：{response.text}",
                        "channel": "slack"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "message": f"Slack 发送异常：{str(e)}",
                "channel": "slack"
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
        发送漏洞通知（Block Kit 格式）
        """
        severity_colors = {
            "critical": "#dc3545",
            "high": "#fd7e14",
            "medium": "#ffc107",
            "low": "#28a745"
        }
        
        color = severity_colors.get(severity.lower(), "#6c757d")
        
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🔒 安全漏洞通知",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*漏洞编号:*\n{cve_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*严重性:*\n{severity.upper()}"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*漏洞标题:*\n{title}"
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*风险评分:*\n<{color}|{risk_score}/100>"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*处理建议:*\n{recommendation}"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*修复方案:*\n```\n{fix_suggestion}\n```"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "查看详情",
                            "emoji": True
                        },
                        "url": link if link else "#",
                        "style": "primary"
                    }
                ]
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "plain_text",
                        "text": "此消息由 AI 漏洞通知工具自动发送",
                        "emoji": True
                    }
                ]
            }
        ]
        
        return await self.send_block_kit(blocks)


# 工厂函数
def create_slack_service(webhook_url: str) -> SlackNotificationService:
    """创建 Slack 通知服务实例"""
    return SlackNotificationService(webhook_url)
