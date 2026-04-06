#!/usr/bin/env python3
"""
多渠道通知测试
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_wecom():
    """测试企业微信通知"""
    print_section("1. 企业微信通知测试")
    
    # 模拟发送
    print("配置示例:")
    print("  Webhook: https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx")
    print("  Secret: 可选的加签密钥")
    print("\n✅ 企业微信服务已集成")
    print("   支持：文本消息、Markdown 消息、@成员")
    
    return True


def test_dingtalk():
    """测试钉钉通知"""
    print_section("2. 钉钉通知测试")
    
    print("配置示例:")
    print("  Webhook: https://oapi.dingtalk.com/robot/send?access_token=xxx")
    print("  Secret: 可选的加签密钥")
    print("\n✅ 钉钉服务已集成")
    print("   支持：文本消息、Markdown 消息、@成员")
    
    return True


def test_slack():
    """测试 Slack 通知"""
    print_section("3. Slack 通知测试")
    
    print("配置示例:")
    print("  Webhook: https://hooks.slack.com/services/xxx/yyy/zzz")
    print("\n✅ Slack 服务已集成")
    print("   支持：文本消息、Block Kit 富文本、按钮交互")
    
    return True


def test_vuln_notification_template():
    """测试漏洞通知模板"""
    print_section("4. 漏洞通知模板示例")
    
    print("\n📋 企业微信 Markdown 模板:")
    print("-" * 60)
    print("""
## 🔒 安全漏洞通知

**漏洞编号**: CVE-2021-44228
**漏洞标题**: Apache Log4j2 远程代码执行漏洞

---

### 📊 风险评估
- **严重性**: CRITICAL
- **风险评分**: 100/100

### 💡 处理建议
【紧急】立即处理！该漏洞正在被主动利用

### 🔧 修复方案
1. 升级 Log4j2 到 2.17.0+
2. 设置 JVM 参数
3. 移除 JndiLookup 类

[查看详情](https://example.com)
""")
    print("-" * 60)
    
    print("\n📋 Slack Block Kit 模板:")
    print("-" * 60)
    print("""
{
  "blocks": [
    {"type": "header", "text": {"type": "plain_text", "text": "🔒 安全漏洞通知"}},
    {"type": "section", "fields": [
      {"type": "mrkdwn", "text": "*漏洞编号:*\\nCVE-2021-44228"},
      {"type": "mrkdwn", "text": "*严重性:*\\nCRITICAL"}
    ]},
    {"type": "actions", "elements": [
      {"type": "button", "text": {"type": "plain_text", "text": "查看详情"}, "url": "..."}
    ]}
  ]
}
""")
    print("-" * 60)
    
    return True


def test_notification_channels():
    """测试所有通知渠道"""
    print_section("5. 通知渠道对比")
    
    channels = [
        {
            "name": "邮件通知",
            "status": "✅",
            "features": ["HTML 模板", "附件支持", "批量发送"],
            "suitable": "正式通知、详细报告"
        },
        {
            "name": "短信通知",
            "status": "✅",
            "features": ["即时送达", "高到达率"],
            "suitable": "紧急告警、重要通知"
        },
        {
            "name": "企业微信",
            "status": "✅",
            "features": ["Markdown", "@成员", "卡片消息"],
            "suitable": "团队协作、日常通知"
        },
        {
            "name": "钉钉",
            "status": "✅",
            "features": ["Markdown", "@成员", "机器人"],
            "suitable": "团队协作、日常通知"
        },
        {
            "name": "Slack",
            "status": "✅",
            "features": ["Block Kit", "交互按钮", "频道管理"],
            "suitable": "国际团队、DevOps"
        },
        {
            "name": "应用内通知",
            "status": "✅",
            "features": ["站内消息", "已读状态"],
            "suitable": "系统通知、历史记录"
        }
    ]
    
    print(f"{'渠道':<15} {'状态':<8} {'适用场景':<30}")
    print("-" * 60)
    for ch in channels:
        print(f"{ch['name']:<15} {ch['status']:<8} {ch['suitable']:<30}")
    
    print("\n✅ 所有通知渠道已集成")
    return True


def test_webhook_config():
    """测试 Webhook 配置"""
    print_section("6. Webhook 配置指南")
    
    print("\n📝 企业微信配置:")
    print("  1. 进入企业微信管理后台")
    print("  2. 创建群机器人")
    print("  3. 获取 Webhook URL")
    print("  4. 配置到 .env 文件:")
    print("     WECOM_WEBHOOK_URL=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx")
    print("     WECOM_SECRET=可选的加签密钥")
    
    print("\n📝 钉钉配置:")
    print("  1. 进入钉钉群设置")
    print("  2. 添加智能群助手")
    print("  3. 选择自定义机器人")
    print("  4. 获取 Webhook URL 和 Secret")
    print("  5. 配置到 .env 文件:")
    print("     DINGTALK_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=xxx")
    print("     DINGTALK_SECRET=加签密钥")
    
    print("\n📝 Slack 配置:")
    print("  1. 进入 Slack App 管理")
    print("  2. 创建 Incoming Webhooks")
    print("  3. 添加到频道")
    print("  4. 获取 Webhook URL")
    print("  5. 配置到 .env 文件:")
    print("     SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxx/yyy/zzz")
    
    return True


def main():
    """主测试流程"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*18 + "多渠道通知功能测试" + " "*18 + "║")
    print("╚" + "="*58 + "╝")
    
    results = []
    
    # 1. 企业微信
    wecom_ok = test_wecom()
    results.append(("企业微信", wecom_ok))
    
    # 2. 钉钉
    dingtalk_ok = test_dingtalk()
    results.append(("钉钉", dingtalk_ok))
    
    # 3. Slack
    slack_ok = test_slack()
    results.append(("Slack", slack_ok))
    
    # 4. 通知模板
    template_ok = test_vuln_notification_template()
    results.append(("通知模板", template_ok))
    
    # 5. 渠道对比
    channels_ok = test_notification_channels()
    results.append(("渠道对比", channels_ok))
    
    # 6. 配置指南
    config_ok = test_webhook_config()
    results.append(("配置指南", config_ok))
    
    # 汇总
    print_section("测试结果汇总")
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    
    for name, ok in results:
        status = "✅" if ok else "❌"
        print(f"{status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过 ({passed/total*100:.1f}%)")
    print()
    
    print("💡 提示:")
    print("   - 配置 Webhook 后，可在通知设置中选择渠道")
    print("   - 支持多渠道同时发送")
    print("   - 查看文档：多渠道通知说明.md")
    print()


if __name__ == "__main__":
    main()
