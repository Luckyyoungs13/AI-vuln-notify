#!/usr/bin/env python3
"""
AI 漏洞通知工具 - 完整功能演示脚本
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"


def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def demo_step_1_create_customer():
    """步骤 1: 创建客户"""
    print_header("步骤 1: 创建企业客户")
    
    customer = {
        "name": "某某科技有限公司",
        "industry": "金融",
        "scale": "large",
        "email": "security@example.com",
        "phone": "13800138000",
        "contact_person": "张安全",
        "tech_stack": ["Java", "Spring Boot", "MySQL", "Redis", "Kafka"],
        "notification_prefs": {
            "email": True,
            "sms": True,
            "in_app": True
        }
    }
    
    resp = requests.post(f"{BASE_URL}/api/customers/create", json=customer)
    result = resp.json()
    
    print(f"✅ 客户创建成功")
    print(f"   名称：{result['data']['name']}")
    print(f"   行业：{result['data']['industry']}")
    print(f"   规模：{result['data']['scale']}")
    print(f"   客户 ID: {result['data']['id']}")
    
    return result['data']['id']


def demo_step_2_create_vulnerability():
    """步骤 2: 创建漏洞记录"""
    print_header("步骤 2: 创建漏洞记录 (Log4j2 漏洞)")
    
    vuln = {
        "cve_id": "CVE-2021-44228",
        "title": "Apache Log4j2 远程代码执行漏洞 (Log4Shell)",
        "description": "Apache Log4j2 JNDI 特性未正确处理用户输入，导致攻击者可通过构造特殊的 JNDI 查找语句执行远程代码。",
        "cvss_score": 10.0,
        "severity": "critical",
        "cwe_id": "CWE-502",
        "affected_products": ["Apache Log4j2 2.0-beta9 至 2.14.1"],
        "exploit_available": True,
        "kev_listed": True,
        "patch_available": True,
        "fix_suggestion": """1. 立即升级 Log4j2 到 2.17.0 或更高版本
2. 如无法立即升级，可设置 JVM 参数：-Dlog4j2.formatMsgNoLookups=true
3. 移除 JndiLookup 类：zip -q -d log4j-core-*.jar org/apache/logging/log4j/core/lookup/JndiLookup.class
4. 部署 WAF 规则拦截相关攻击
5. 监控 outbound JNDI 连接请求"""
    }
    
    resp = requests.post(f"{BASE_URL}/api/vulnerabilities/create", json=vuln)
    result = resp.json()
    
    if result.get('success'):
        print(f"✅ 漏洞创建成功")
        print(f"   CVE 编号：{result['data']['cve_id']}")
        print(f"   标题：{result['data']['title']}")
        print(f"   CVSS 评分：{result['data']['cvss_score']}")
        print(f"   严重性：{result['data']['severity']}")
        print(f"   漏洞 ID: {result['data']['id']}")
        return result['data']
    else:
        # 可能已存在，获取现有数据
        resp = requests.get(f"{BASE_URL}/api/vulnerabilities/CVE-2021-44228")
        if resp.status_code == 200:
            result = resp.json()
            print(f"ℹ️  使用现有漏洞记录")
            print(f"   CVE 编号：{result['data']['cve_id']}")
            print(f"   CVSS 评分：{result['data']['cvss_score']}")
            return result['data']
        
        print(f"❌ 漏洞创建失败：{result}")
        return None


def demo_step_3_assign_vulnerability(customer_id, vuln_data):
    """步骤 3: 为客户分配漏洞"""
    print_header("步骤 3: 为客户分配漏洞并评估风险")
    
    # 先获取漏洞 ID（如果传入的是详情）
    vuln_id = vuln_data.get('id')
    
    if not vuln_id:
        # 从数据库获取
        resp = requests.get(f"{BASE_URL}/api/vulnerabilities/CVE-2021-44228")
        if resp.status_code == 200:
            vuln_id = resp.json()['data']['id']
    
    assign_data = {
        "vulnerability_id": vuln_id
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/customers/{customer_id}/vulnerabilities",
        json=assign_data
    )
    result = resp.json()
    
    if result.get('success') or "risk_score" in result.get('data', {}):
        data = result.get('data', {})
        print(f"✅ 漏洞分配成功")
        print(f"   关联 ID: {data.get('id')}")
        print(f"   风险评分：{data.get('risk_score', 'N/A')}/100")
        print(f"   优先级：{data.get('priority', 'N/A')}/5")
        print(f"   严重性：{data.get('severity', 'N/A')}")
        print(f"   建议：{data.get('recommendation', 'N/A')[:50]}...")
        return data.get('id')
    else:
        # 可能已分配，直接获取关联记录
        print(f"ℹ️  漏洞已分配，获取关联记录...")
        resp = requests.get(f"{BASE_URL}/api/customers/{customer_id}")
        if resp.status_code == 200:
            customer_detail = resp.json().get('data', {})
            print(f"   客户漏洞关联数：{customer_detail.get('vulnerability_count', 0)}")
            print(f"   待处理：{customer_detail.get('pending_vulns', 0)}")
        return None


def demo_step_4_ai_assessment(customer_id):
    """步骤 4: AI 风险评估"""
    print_header("步骤 4: AI 风险评估详情")
    
    resp = requests.post(
        f"{BASE_URL}/api/vulnerabilities/assess",
        params={"cve_id": "CVE-2021-44228", "customer_id": customer_id}
    )
    
    if resp.status_code == 200:
        result = resp.json()
        assessment = result.get('data', {}).get('assessment', {})
        
        print(f"📊 AI 风险评估结果")
        print(f"   风险评分：{assessment.get('risk_score', 0)}/100")
        print(f"   优先级：{assessment.get('priority', 0)}/5")
        print(f"   严重性：{assessment.get('severity', 'unknown')}")
        print(f"\n   评估因子:")
        factors = assessment.get('factors', {})
        print(f"     - CVSS 基础分：{factors.get('cvss_base', 0)}")
        print(f"     - 行业权重 ({'金融'}): {factors.get('industry_weight', 1.0)}")
        print(f"     - 规模权重 (large): {factors.get('scale_weight', 1.0)}")
        print(f"     - 威胁情报因子：{factors.get('threat_factor', 1.0)}")
        print(f"     - 补丁因子：{factors.get('patch_factor', 1.0)}")
        print(f"\n   处理建议：{assessment.get('recommendation', 'N/A')}")
    else:
        print(f"❌ 评估失败：{resp.text}")


def demo_step_5_send_notification(customer_vuln_id):
    """步骤 5: 发送漏洞通知"""
    print_header("步骤 5: 发送多渠道漏洞通知")
    
    if not customer_vuln_id:
        print("⚠️  跳过：无有效的关联 ID")
        return
    
    notify_data = {
        "customer_vuln_id": customer_vuln_id,
        "channels": ["in_app", "email"]
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/notifications/send",
        json=notify_data
    )
    result = resp.json()
    
    print(f"📬 通知发送结果")
    print(f"   成功：{result.get('success', False)}")
    print(f"   消息：{result.get('message', 'N/A')}")
    
    if 'results' in result:
        for r in result['results']:
            print(f"   - 渠道：{r.get('channel')}, 状态：{r.get('success')}")


def demo_step_6_view_history():
    """步骤 6: 查看通知历史"""
    print_header("步骤 6: 查看通知历史记录")
    
    resp = requests.get(f"{BASE_URL}/api/notifications/history", params={"limit": 10})
    
    if resp.status_code == 200:
        result = resp.json()
        notifications = result.get('data', [])
        
        print(f"📋 通知历史记录 (最近 {len(notifications)} 条)")
        for n in notifications:
            status_icon = "✅" if n.get('status') == 'sent' else "❌"
            print(f"   {status_icon} [{n.get('channel')}] {n.get('subject', 'N/A')[:40]}")
            print(f"      状态：{n.get('status')} | 时间：{n.get('sent_at', 'N/A')}")
    else:
        print(f"❌ 获取失败：{resp.text}")


def demo_step_7_system_stats():
    """步骤 7: 系统统计"""
    print_header("步骤 7: 系统统计信息")
    
    resp = requests.get(f"{BASE_URL}/stats")
    
    if resp.status_code == 200:
        result = resp.json()
        stats = result.get('data', {})
        
        print(f"📈 系统统计")
        print(f"   👥 客户总数：{stats.get('customers', 0)}")
        print(f"   🔒 漏洞总数：{stats.get('vulnerabilities', 0)}")
        print(f"   📬 通知总数：{stats.get('notifications', 0)}")
        print(f"   🔗 关联记录：{stats.get('customer_vulnerabilities', 0)}")
    else:
        print(f"❌ 获取失败：{resp.text}")


def main():
    """主演示流程"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*20 + "AI 漏洞通知工具 - 功能演示" + " "*20 + "║")
    print("╚" + "="*68 + "╝")
    print(f"\n开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 步骤 1: 创建客户
        customer_id = demo_step_1_create_customer()
        
        # 步骤 2: 创建漏洞
        vuln_data = demo_step_2_create_vulnerability()
        
        # 步骤 3: 分配漏洞
        customer_vuln_id = demo_step_3_assign_vulnerability(customer_id, vuln_data)
        
        # 步骤 4: AI 风险评估
        demo_step_4_ai_assessment(customer_id)
        
        # 步骤 5: 发送通知
        demo_step_5_send_notification(customer_vuln_id)
        
        # 步骤 6: 查看历史
        demo_step_6_view_history()
        
        # 步骤 7: 系统统计
        demo_step_7_system_stats()
        
        print("\n" + "="*70)
        print("  ✅ 演示完成！")
        print("="*70 + "\n")
        
        print("📍 访问地址:")
        print("   前端界面：http://www.kdsec.cloud:5173")
        print("   API 文档：http://www.kdsec.cloud:8000/docs")
        print()
        
    except Exception as e:
        print(f"\n❌ 演示过程中出错：{e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
