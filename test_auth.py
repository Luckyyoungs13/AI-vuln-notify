#!/usr/bin/env python3
"""
用户认证功能测试
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_register():
    """测试用户注册"""
    print_section("1. 用户注册")
    
    user_data = {
        "username": "admin",
        "email": "admin@example.com",
        "password": "Admin@123",
        "role": "admin"
    }
    
    resp = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 注册成功")
        return True
    elif "已存在" in str(result.get("detail", "")):
        print("ℹ️  用户已存在，继续测试")
        return True
    else:
        print("❌ 注册失败")
        return False


def test_login():
    """测试用户登录"""
    print_section("2. 用户登录")
    
    login_data = {
        "username": "admin",
        "password": "Admin@123"
    }
    
    # 使用 OAuth2 表单格式
    form_data = {
        "username": login_data["username"],
        "password": login_data["password"]
    }
    
    resp = requests.post(f"{BASE_URL}/api/auth/login", data=form_data)
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if "access_token" in result:
        print("✅ 登录成功")
        print(f"令牌类型：{result.get('token_type')}")
        print(f"过期时间：{result.get('expires_in')} 秒")
        return result["access_token"]
    else:
        print("❌ 登录失败")
        return None


def test_get_current_user(token):
    """测试获取当前用户信息"""
    print_section("3. 获取当前用户信息")
    
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 获取成功")
        data = result.get("data", {})
        print(f"用户名：{data.get('username')}")
        print(f"邮箱：{data.get('email')}")
        print(f"角色：{data.get('role')}")
        return True
    else:
        print("❌ 获取失败")
        return False


def test_change_password(token):
    """测试修改密码"""
    print_section("4. 修改密码")
    
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "old_password": "Admin@123",
        "new_password": "NewAdmin@456"
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/auth/change-password",
        headers=headers,
        json=data
    )
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 密码修改成功")
        
        # 测试新密码登录
        print("\n📝 测试新密码登录...")
        form_data = {
            "username": "admin",
            "password": "NewAdmin@456"
        }
        resp = requests.post(f"{BASE_URL}/api/auth/login", data=form_data)
        if resp.status_code == 200:
            print("✅ 新密码登录成功")
            return resp.json()["access_token"]
        else:
            print("❌ 新密码登录失败")
            return None
    else:
        print("❌ 密码修改失败")
        return None


def test_protected_route(token):
    """测试受保护的路由"""
    print_section("5. 测试受保护的路由（创建客户）")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    customer_data = {
        "name": "认证测试客户",
        "industry": "互联网",
        "scale": "medium",
        "email": "test@example.com"
    }
    
    resp = requests.post(
        f"{BASE_URL}/api/customers/create",
        headers=headers,
        json=customer_data
    )
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 受保护路由访问成功")
        return True
    else:
        print("❌ 访问失败")
        return False


def test_logout(token):
    """测试登出"""
    print_section("6. 用户登出")
    
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{BASE_URL}/api/auth/logout", headers=headers)
    result = resp.json()
    
    print(f"状态码：{resp.status_code}")
    print(f"响应：{json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("✅ 登出成功")
        return True
    else:
        print("❌ 登出失败")
        return False


def main():
    """主测试流程"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*22 + "用户认证功能测试" + " "*22 + "║")
    print("╚" + "="*58 + "╝")
    
    results = []
    
    # 1. 注册
    reg_ok = test_register()
    results.append(("用户注册", reg_ok))
    
    # 2. 登录
    token = test_login()
    results.append(("用户登录", token is not None))
    
    if not token:
        print("\n❌ 登录失败，终止测试")
        return
    
    # 3. 获取用户信息
    me_ok = test_get_current_user(token)
    results.append(("获取用户信息", me_ok))
    
    # 4. 修改密码
    new_token = test_change_password(token)
    results.append(("修改密码", new_token is not None))
    
    if new_token:
        token = new_token
    
    # 5. 受保护路由
    protected_ok = test_protected_route(token)
    results.append(("受保护路由", protected_ok))
    
    # 6. 登出
    logout_ok = test_logout(token)
    results.append(("用户登出", logout_ok))
    
    # 汇总
    print_section("测试结果汇总")
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    
    for name, ok in results:
        status = "✅" if ok else "❌"
        print(f"{status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过 ({passed/total*100:.1f}%)")
    print()


if __name__ == "__main__":
    main()
