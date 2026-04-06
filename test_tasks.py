#!/usr/bin/env python3
"""
定时任务功能测试
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_sync_vulnerabilities():
    """测试漏洞同步任务"""
    print_section("1. 触发漏洞同步任务")
    
    resp = requests.post(
        f"{BASE_URL}/api/tasks/sync-vulnerabilities",
        json={
            "severity": "critical",
            "limit": 10
        }
    )
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 任务提交成功")
        return result.get("task_id")
    else:
        print("❌ 任务提交失败")
        return None


def test_sync_kev():
    """测试 KEV 同步任务"""
    print_section("2. 触发 CISA KEV 同步任务")
    
    resp = requests.post(f"{BASE_URL}/api/tasks/sync-kev")
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 任务提交成功")
        return result.get("task_id")
    else:
        print("❌ 任务提交失败")
        return None


def test_assess_risks():
    """测试风险评估任务"""
    print_section("3. 触发风险评估任务")
    
    resp = requests.post(f"{BASE_URL}/api/tasks/assess-risks", json={})
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 任务提交成功")
        return result.get("task_id")
    else:
        print("❌ 任务提交失败")
        return None


def test_task_status(task_id):
    """测试任务状态查询"""
    print_section(f"4. 查询任务状态 - {task_id}")
    
    if not task_id:
        print("⚠️  跳过：无任务 ID")
        return None
    
    resp = requests.get(f"{BASE_URL}/api/tasks/task-status/{task_id}")
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        status = result.get("status")
        print(f"任务状态：{status}")
        
        if result.get("result"):
            print(f"任务结果：{json.dumps(result.get('result'), indent=2, ensure_ascii=False)}")
        
        return status
    else:
        print("❌ 查询失败")
        return None


def test_process_notifications():
    """测试通知处理任务"""
    print_section("5. 触发通知处理任务")
    
    resp = requests.post(f"{BASE_URL}/api/tasks/process-notifications")
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 任务提交成功")
        return result.get("task_id")
    else:
        print("❌ 任务提交失败")
        return None


def test_cleanup_data():
    """测试数据清理任务"""
    print_section("6. 触发数据清理任务")
    
    resp = requests.post(
        f"{BASE_URL}/api/tasks/cleanup-data",
        json={"days": 30}
    )
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 任务提交成功")
        return result.get("task_id")
    else:
        print("❌ 任务提交失败")
        return None


def check_celery_worker():
    """检查 Celery Worker 状态"""
    print_section("📊 Celery Worker 状态检查")
    
    try:
        # 检查 Redis
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        if r.ping():
            print("✅ Redis 连接正常")
            
            # 检查 Celery 队列
            queue_size = r.llen('celery')
            print(f"📋 任务队列大小：{queue_size}")
            
            # 检查 Worker
            inspect = r.hkeys('celery@*')
            if inspect:
                print(f"✅ 活跃的 Worker: {len(inspect)}")
            else:
                print("⚠️  未检测到活跃的 Worker")
            
            return True
        else:
            print("❌ Redis 连接失败")
            return False
    except Exception as e:
        print(f"❌ 检查失败：{e}")
        print("⚠️  请确保 Redis 服务已启动")
        return False


def main():
    """主测试流程"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*20 + "定时任务功能测试" + " "*20 + "║")
    print("╚" + "="*58 + "╝")
    
    # 检查 Celery Worker
    worker_ok = check_celery_worker()
    
    if not worker_ok:
        print("\n⚠️  Celery Worker 未运行，部分测试将失败")
        print("   启动 Worker: celery -A app.celery_config worker --loglevel=info")
        print()
    
    results = []
    task_ids = []
    
    # 1. 漏洞同步
    task_id = test_sync_vulnerabilities()
    task_ids.append(task_id)
    results.append(("漏洞同步", task_id is not None))
    
    # 2. KEV 同步
    task_id = test_sync_kev()
    task_ids.append(task_id)
    results.append(("KEV 同步", task_id is not None))
    
    # 3. 风险评估
    task_id = test_assess_risks()
    task_ids.append(task_id)
    results.append(("风险评估", task_id is not None))
    
    # 4. 查询任务状态（等待 3 秒）
    print("\n⏳ 等待 3 秒后查询任务状态...")
    time.sleep(3)
    
    if task_ids[0]:
        status = test_task_status(task_ids[0])
        results.append(("任务状态查询", status in ['SUCCESS', 'PENDING', 'STARTED']))
    else:
        results.append(("任务状态查询", False))
    
    # 5. 通知处理
    task_id = test_process_notifications()
    task_ids.append(task_id)
    results.append(("通知处理", task_id is not None))
    
    # 6. 数据清理
    task_id = test_cleanup_data()
    task_ids.append(task_id)
    results.append(("数据清理", task_id is not None))
    
    # 汇总
    print_section("测试结果汇总")
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    
    for name, ok in results:
        status = "✅" if ok else "❌"
        print(f"{status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过 ({passed/total*100:.1f}%)")
    print()
    
    print("📝 提示:")
    print("   - 查看 Worker 日志：tail -f logs/celery_worker.log")
    print("   - 查看 Beat 日志：tail -f logs/celery_beat.log")
    print("   - 查看任务队列：redis-cli -> LLEN celery")
    print()


if __name__ == "__main__":
    main()
