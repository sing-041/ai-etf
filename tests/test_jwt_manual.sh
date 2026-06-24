#!/bin/bash
# JWT 认证手动测试脚本
# 使用方法: bash tests/test_jwt_manual.sh

set -e

BASE_URL="${TEST_BASE_URL:-http://localhost:8000}"
EMAIL="${TEST_EMAIL:-test@example.com}"
PASSWORD="${TEST_PASSWORD:-test123456}"

echo "=========================================="
echo "JWT 认证手动测试"
echo "=========================================="
echo ""

# 1. 登录
echo "1. 登录获取 token..."
LOGIN_RESP=$(curl -s -X POST "$BASE_URL/api/secure-chat/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$EMAIL\", \"password\": \"$PASSWORD\"}")

echo "响应: $LOGIN_RESP"

# 提取 token
TOKEN=$(echo "$LOGIN_RESP" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo "❌ 登录失败，未获取到 token"
    exit 1
fi

echo "✅ 获取到 token: ${TOKEN:0:20}..."
echo ""

# 2. 用 token 发送消息
echo "2. 用 token 发送消息..."
curl -s -X POST "$BASE_URL/api/secure-chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"question": "你好，这是测试消息"}' | head -c 500

echo ""
echo ""

# 3. 获取会话列表
echo "3. 获取会话列表..."
curl -s -X GET "$BASE_URL/api/secure-chat/chats" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

echo ""

# 4. 无 token 访问（应该失败）
echo "4. 测试无 token 访问（应返回 422）..."
RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/secure-chat" \
  -H "Content-Type: application/json" \
  -d '{"question": "你好"}')
HTTP_CODE=$(echo "$RESP" | tail -1)
echo "状态码: $HTTP_CODE"

if [ "$HTTP_CODE" = "422" ]; then
    echo "✅ 正确拒绝无 token 请求"
else
    echo "❌ 预期 422，实际 $HTTP_CODE"
fi
echo ""

# 5. 错误 token 访问（应该失败）
echo "5. 测试错误 token 访问（应返回 401）..."
RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/secure-chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer invalid_token_here" \
  -d '{"question": "你好"}')
HTTP_CODE=$(echo "$RESP" | tail -1)
echo "状态码: $HTTP_CODE"

if [ "$HTTP_CODE" = "401" ]; then
    echo "✅ 正确拒绝无效 token"
else
    echo "❌ 预期 401，实际 $HTTP_CODE"
fi

echo ""
echo "=========================================="
echo "测试完成!"
echo "=========================================="
