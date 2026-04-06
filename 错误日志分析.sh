#!/bin/bash

# 错误日志分析脚本

echo "======================================"
echo "  AI 漏洞通知工具 - 错误日志分析"
echo "======================================"
echo ""

# 1. 检查后端日志
echo "📋 1. 后端登录请求分析"
echo "--------------------------------------"
if [ -f "/root/.openclaw/workspace/ai-vuln-notify/backend/logs/backend.log" ]; then
    echo "最近的登录请求："
    grep "POST /api/auth/login" /root/.openclaw/workspace/ai-vuln-notify/backend/logs/backend.log | tail -10
    
    echo ""
    echo "登录统计："
    echo "  成功 (200): $(grep "POST /api/auth/login.*200" /root/.openclaw/workspace/ai-vuln-notify/backend/logs/backend.log | wc -l)"
    echo "  失败 (401): $(grep "POST /api/auth/login.*401" /root/.openclaw/workspace/ai-vuln-notify/backend/logs/backend.log | wc -l)"
else
    echo "❌ 后端日志文件不存在"
fi

echo ""
echo "======================================"

# 2. 检查前端日志
echo "📋 2. 前端服务状态"
echo "--------------------------------------"
if [ -f "/root/.openclaw/workspace/ai-vuln-notify/frontend/logs/frontend.log" ]; then
    tail -5 /root/.openclaw/workspace/ai-vuln-notify/frontend/logs/frontend.log
else
    echo "❌ 前端日志文件不存在"
fi

echo ""
echo "======================================"

# 3. 检查服务状态
echo "📋 3. 服务运行状态"
echo "--------------------------------------"
echo "后端服务 (8000):"
if netstat -tlnp 2>/dev/null | grep -q ":8000"; then
    echo "  ✅ 运行中"
else
    echo "  ❌ 未运行"
fi

echo "前端服务 (5173):"
if netstat -tlnp 2>/dev/null | grep -q ":5173"; then
    echo "  ✅ 运行中"
else
    echo "  ❌ 未运行"
fi

echo ""
echo "======================================"

# 4. 测试登录 API
echo "📋 4. 登录 API 测试"
echo "--------------------------------------"
echo "本地测试："
result=$(curl -s -X POST http://localhost:8000/api/auth/login -d "username=admin&password=Admin@123456")
if echo "$result" | grep -q "access_token"; then
    echo "  ✅ 登录成功"
    echo "  Token: $(echo $result | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'][:50]+'...')" 2>/dev/null || echo "获取成功")"
else
    echo "  ❌ 登录失败"
    echo "  响应：$result"
fi

echo ""
echo "公网 IP 测试："
result=$(curl -s -X POST http://49.51.245.237:8000/api/auth/login -d "username=admin&password=Admin@123456")
if echo "$result" | grep -q "access_token"; then
    echo "  ✅ 登录成功"
else
    echo "  ❌ 登录失败"
    echo "  响应：$result"
fi

echo ""
echo "======================================"

# 5. 检查数据库
echo "📋 5. 数据库状态"
echo "--------------------------------------"
if [ -f "/root/.openclaw/workspace/ai-vuln-notify/backend/vuln_notify.db" ]; then
    echo "数据库文件：✅ 存在"
    cd /root/.openclaw/workspace/ai-vuln-notify/backend && python3 << 'EOF'
from app.models.database import SessionLocal, User
db = SessionLocal()
users = db.query(User).all()
print(f"用户数量：{len(users)}")
for u in users:
    print(f"  - {u.username} ({u.role}) - 激活：{'是' if u.is_active else '否'}")
db.close()
EOF
else
    echo "❌ 数据库文件不存在"
fi

echo ""
echo "======================================"

# 6. 常见问题检查
echo "📋 6. 常见问题检查"
echo "--------------------------------------"

# 检查 axios 配置
echo "前端 API 配置："
if grep -q "http://localhost:8000" /root/.openclaw/workspace/ai-vuln-notify/frontend/src/main.js; then
    echo "  ✅ axios baseURL: http://localhost:8000"
else
    echo "  ⚠️  axios baseURL 可能配置错误"
fi

# 检查 CORS
echo "后端 CORS 配置："
if grep -q 'allow_origins=\["\*"\]' /root/.openclaw/workspace/ai-vuln-notify/backend/app/main.py; then
    echo "  ✅ CORS 允许所有来源"
else
    echo "  ⚠️  CORS 配置可能有限制"
fi

echo ""
echo "======================================"

# 7. 建议和解决方案
echo "💡 建议和解决方案"
echo "--------------------------------------"
echo ""
echo "如果后端 API 测试成功但前端无法登录："
echo ""
echo "1. 清除浏览器缓存"
echo "   - 手机：设置 → 隐私 → 清除数据"
echo "   - 或使用无痕模式"
echo ""
echo "2. 强制刷新页面"
echo "   - 手机：下拉刷新"
echo "   - 电脑：Ctrl+F5 或 Cmd+Shift+R"
echo ""
echo "3. 检查访问地址"
echo "   - 使用：http://49.51.245.237:5173/login"
echo "   - 不要使用域名（未解析）"
echo ""
echo "4. 确认账号密码"
echo "   - 用户名：admin (全小写)"
echo "   - 密码：Admin@123456 (注意大小写)"
echo ""
echo "5. 查看浏览器控制台"
echo "   - 按 F12 打开开发者工具"
echo "   - 查看 Console 和 Network 标签"
echo "   - 截图错误信息"
echo ""
echo "======================================"
