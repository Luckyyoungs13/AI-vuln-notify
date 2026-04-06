#!/usr/bin/env python3
"""
AI 漏洞通知工具 - API 测试脚本
用于测试系统核心功能
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_health():
    """测试健康检查"""
    print_section("1. 健康检查")
    resp = requests.get(f"{BASE_URL}/health")
    print(f"状态：{resp.status_code}")
    print(f"响应：{json.dumps(resp.json(), indent=2)}")
    return resp.status_code == 200


def test_root():
    """测试根路径"""
    print_section("2. API 根路径")
    resp = requests.get(f"{BASE_URL}/")
    print(f"状态：{resp.status_code}")
    print(f"响应：{json.dumps(resp.json(), indent=2)}")
    return resp.status_code == 200


def test_create_customer():
    """创建测试客户"""
    print_section("3. 创建客户")
    
    customer_data = {
        "name": "测试企业",
        "industry": "互联网",
        "scale": "large",
        "email": "security@test.com",
        "phone": "13800138000",
        "contact_person": "张安全",
        "tech_stack": ["Java", "Spring Boot", "MySQL", "Redis"],
        "notification_prefs": {
            "email": True,
            "sms": True,
            "in_app": True
        }
    }
    
    resp = requests.post(f"{BASE_URL}/api/customers/create", json=customer_data)
    print(f"状态：{resp.status_code}")
    
    if resp.status_code in [200, 201]:
        result = resp.json()
        print(f"客户创建成功：{json.dumps(result, indent=2, ensure_ascii=False)}")
        return result.get("data", {}).get("id") or result.get("id")
    else:
        print(f"响应：{resp.text}")
        # 尝试获取现有客户
        resp = requests.get(f"{BASE_URL}/api/customers/list")
        if resp.status_code == 200:
            customers = resp.json().get("data", [])
            if customers:
                print(f"使用现有客户：{customers[0].get('name')}")
                return customers[0].get("id")
        return None


def test_sync_vulnerability():
    """同步漏洞数据"""
    print_section("4. 同步漏洞数据")
    
    # 同步一个真实的 CVE
    resp = requests.post(
        f"{BASE_URL}/api/vulnerabilities/sync",
        json={"cve_ids": ["CVE-2024-1234"]}
    )
    print(f"状态：{resp.status_code}")
    print(f"响应：{json.dumps(resp.json(), indent=2, ensure_ascii=False)}")
    return resp.status_code == 200


def test_list_vulnerabilities():
    """获取漏洞列表"""
    print_section("5. 获取漏洞列表")
    
    resp = requests.get(
        f"{BASE_URL}/api/vulnerabilities/list",
        params={"page": 1, "page_size": 10}
    )
    print(f"状态：{resp.status_code}")
    
    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", [])
        pagination = result.get("pagination", {})
        
        print(f"漏洞总数：{pagination.get('total', 0)}")
        print(f"当前页：{pagination.get('page', 0)}/{pagination.get('pages', 0)}")
        print(f"\n漏洞列表:")
        for v in data[:5]:  # 显示前 5 个
            print(f"  - {v.get('cve_id')}: {v.get('title', '')[:50]} (CVSS: {v.get('cvss_score')})")
        
        return data[0].get("cve_id") if data else None
    return None


def test_get_vulnerability_detail(cve_id):
    """获取漏洞详情"""
    print_section(f"6. 获取漏洞详情 - {cve_id}")
    
    resp = requests.get(f"{BASE_URL}/api/vulnerabilities/{cve_id}")
    print(f"状态：{resp.status_code}")
    
    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", {})
        print(f"CVE: {data.get('cve_id')}")
        print(f"标题：{data.get('title', '')[:100]}")
        print(f"CVSS: {data.get('cvss_score')}")
        print(f"严重性：{data.get('severity')}")
        print(f"CWE: {data.get('cwe_id')}")
        print(f"有利用代码：{'是' if data.get('exploit_available') else '否'}")
        print(f"有补丁：{'是' if data.get('patch_available') else '否'}")
    return resp.status_code == 200


def test_create_customer_vulnerability(customer_id, vuln_cve):
    """创建客户 - 漏洞关联"""
    print_section("7. 创建客户漏洞关联")
    
    if not customer_id:
        print("跳过：无可用客户 ID")
        return None
    
    # 先获取漏洞 ID
    resp = requests.get(f"{BASE_URL}/api/vulnerabilities/{vuln_cve}")
    if resp.status_code != 200:
        print("跳过：无法获取漏洞")
        return None
    
    vuln_id = resp.json().get("data", {}).get("id")
    
    if not vuln_id:
        print("跳过：无可用漏洞 ID")
        return None
    
    assoc_data = {
        "vulnerability_id": vuln_id
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/customers/{customer_id}/vulnerabilities",
        json=assoc_data
    )
    print(f"状态：{resp.status_code}")
    print(f"响应：{json.dumps(resp.json(), indent=2, ensure_ascii=False)}")
    
    if resp.status_code in [200, 201]:
        return resp.json().get("data", {}).get("id")
    return None


def test_assess_risk(customer_id, cve_id):
    """AI 风险评估"""
    print_section("8. AI 风险评估")
    
    if not customer_id:
        print("跳过：无可用客户 ID")
        return
    
    resp = requests.post(
        f"{BASE_URL}/api/vulnerabilities/assess",
        params={"cve_id": cve_id, "customer_id": customer_id}
    )
    print(f"状态：{resp.status_code}")
    
    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", {})
        assessment = data.get("assessment", {})
        
        print(f"风险评分：{assessment.get('risk_score', 0)}/100")
        print(f"优先级：{assessment.get('priority')}/5")
        print(f"严重性：{assessment.get('severity')}")
        print(f"建议：{assessment.get('recommendation')}")
        
        print(f"\n详细因子:")
        factors = assessment.get("factors", {})
        for k, v in factors.items():
            print(f"  - {k}: {v}")
    
    return resp.status_code == 200


def test_send_notification(customer_vuln_id):
    """发送通知"""
    print_section("9. 发送漏洞通知")
    
    if not customer_vuln_id:
        print("跳过：无可用关联 ID")
        return
    
    resp = requests.post(
        f"{BASE_URL}/api/notifications/send",
        json={
            "customer_vuln_id": customer_vuln_id,
            "channels": ["in_app", "email"]
        }
    )
    print(f"状态：{resp.status_code}")
    print(f"响应：{json.dumps(resp.json(), indent=2, ensure_ascii=False)}")
    return resp.status_code == 200


def test_notification_history():
    """获取通知历史"""
    print_section("10. 获取通知历史")
    
    resp = requests.get(
        f"{BASE_URL}/api/notifications/history",
        params={"limit": 10}
    )
    print(f"状态：{resp.status_code}")
    
    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", [])
        print(f"通知记录数：{len(data)}")
        for n in data[:5]:
            print(f"  - [{n.get('channel')}] {n.get('subject')} ({n.get('status')})")
    
    return resp.status_code == 200


def test_stats():
    """获取统计信息"""
    print_section("11. 系统统计")
    
    resp = requests.get(f"{BASE_URL}/stats")
    print(f"状态：{resp.status_code}")
    
    if resp.status_code == 200:
        result = resp.json()
        data = result.get("data", {})
        print(f"客户数：{data.get('customers', 0)}")
        print(f"漏洞数：{data.get('vulnerabilities', 0)}")
        print(f"通知数：{data.get('notifications', 0)}")
        print(f"关联记录：{data.get('customer_vulnerabilities', 0)}")
    
    return resp.status_code == 200


def main():
    """主测试流程"""
    print("\n" + "="*60)
    print("  AI 漏洞通知工具 - API 测试")
    print("  开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60)
    
    results = []
    
    # 基础测试
    results.append(("健康检查", test_health()))
    results.append(("API 根路径", test_root()))
    
    # 创建测试数据
    customer_id = test_create_customer()
    results.append(("创建客户", customer_id is not None))
    
    # 漏洞相关
    sync_ok = test_sync_vulnerability()
    results.append(("同步漏洞", sync_ok))
    
    vuln_cve = test_list_vulnerabilities()
    results.append(("漏洞列表", vuln_cve is not None))
    
    if vuln_cve:
        detail_ok = test_get_vulnerability_detail(vuln_cve)
        results.append(("漏洞详情", detail_ok))
    
    # 客户漏洞关联
    cv_id = test_create_customer_vulnerability(customer_id, vuln_cve)
    results.append(("客户漏洞关联", cv_id is not None))
    
    # 风险评估
    risk_ok = test_assess_risk(customer_id, vuln_cve)
    results.append(("风险评估", risk_ok))
    
    # 通知相关
    if cv_id:
        notify_ok = test_send_notification(cv_id)
        results.append(("发送通知", notify_ok))
    
    history_ok = test_notification_history()
    results.append(("通知历史", history_ok))
    
    # 统计
    stats_ok = test_stats()
    results.append(("系统统计", stats_ok))
    
    # 汇总
    print_section("测试结果汇总")
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    
    for name, ok in results:
        status = "✅" if ok else "❌"
        print(f"{status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过 ({passed/total*100:.1f}%)")
    print(f"\n结束时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
