"""
JWT 认证测试

测试 secure_chat.py 的 JWT 认证功能：
1. 登录获取 token
2. 用 token 访问受保护接口
3. 无 token / 错误 token 被拒绝
"""
import pytest
import httpx
import os


# ========== 配置 ==========

BASE_URL = os.getenv("TEST_BASE_URL", "http://localhost:8000")

# 测试账号（需要在 Supabase 中预先创建）
TEST_EMAIL = os.getenv("TEST_EMAIL", "test@example.com")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "test123456")


# ========== Fixtures ==========

@pytest.fixture(scope="module")
def client():
    """创建 HTTP 客户端"""
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as c:
        yield c


@pytest.fixture(scope="module")
def auth_token(client):
    """登录获取 JWT token"""
    resp = client.post("/api/secure-chat/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    data = resp.json()
    assert "access_token" in data
    return data["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """带 JWT 的请求头"""
    return {"Authorization": f"Bearer {auth_token}"}


# ========== 测试用例 ==========

class TestLogin:
    """登录接口测试"""

    def test_login_success(self, client):
        """正确邮箱密码登录成功"""
        resp = client.post("/api/secure-chat/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "user_id" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client):
        """密码错误返回 401"""
        resp = client.post("/api/secure-chat/login", json={
            "email": TEST_EMAIL,
            "password": "wrong_password"
        })
        assert resp.status_code == 401

    def test_login_wrong_email(self, client):
        """邮箱不存在返回 401"""
        resp = client.post("/api/secure-chat/login", json={
            "email": "nonexistent@example.com",
            "password": "any_password"
        })
        assert resp.status_code == 401


class TestAuthentication:
    """JWT 认证测试"""

    def test_no_token_rejected(self, client):
        """无 token 访问受保护接口返回 422（缺少 header）"""
        resp = client.post("/api/secure-chat", json={
            "question": "你好"
        })
        # FastAPI 的 Header(...) 必填参数会返回 422
        assert resp.status_code == 422

    def test_invalid_token_rejected(self, client):
        """无效 token 返回 401"""
        resp = client.post("/api/secure-chat", json={
            "question": "你好"
        }, headers={"Authorization": "Bearer invalid_token_here"})
        assert resp.status_code == 401
        assert "无效" in resp.json()["detail"] or "过期" in resp.json()["detail"]

    def test_expired_token_rejected(self, client):
        """过期 token 返回 401"""
        # 这是一个已过期的 token 样例（实际测试需要生成真实过期 token）
        expired_token = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwiZXhwIjoxNjAwMDAwMDAwfQ.invalid"
        resp = client.post("/api/secure-chat", json={
            "question": "你好"
        }, headers={"Authorization": f"Bearer {expired_token}"})
        assert resp.status_code == 401

    def test_malformed_auth_header(self, client):
        """错误的 Authorization 格式返回 401"""
        resp = client.post("/api/secure-chat", json={
            "question": "你好"
        }, headers={"Authorization": "Basic dXNlcjpwYXNz"})
        assert resp.status_code == 401

    def test_valid_token_accepted(self, client, auth_headers):
        """有效 token 可以访问受保护接口"""
        resp = client.post("/api/secure-chat", json={
            "question": "你好"
        }, headers=auth_headers)
        # 流式响应返回 200
        assert resp.status_code == 200


class TestProtectedEndpoints:
    """受保护端点测试"""

    def test_send_message(self, client, auth_headers):
        """发送消息（创建新会话）"""
        resp = client.post("/api/secure-chat", json={
            "question": "你好，这是测试消息"
        }, headers=auth_headers)
        assert resp.status_code == 200
        # 流式响应的内容类型
        assert "text/event-stream" in resp.headers.get("content-type", "")

    def test_list_chats(self, client, auth_headers):
        """获取会话列表"""
        resp = client.get("/api/secure-chat/chats", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "total" in data
        assert "chats" in data

    def test_list_chats_no_auth(self, client):
        """无 token 获取会话列表失败"""
        resp = client.get("/api/secure-chat/chats")
        assert resp.status_code == 422

    def test_get_chat_messages_not_found(self, client, auth_headers):
        """获取不存在的会话消息返回 404"""
        fake_chat_id = "00000000-0000-0000-0000-000000000000"
        resp = client.get(f"/api/secure-chat/chats/{fake_chat_id}/messages", headers=auth_headers)
        assert resp.status_code == 404


# ========== 手动测试命令 ==========

def print_manual_test_commands():
    """
    打印手动 curl 测试命令（不自动运行）
    """
    commands = f"""
========== 手动测试命令 ==========

# 1. 登录获取 token
curl -X POST "{BASE_URL}/api/secure-chat/login" \\
  -H "Content-Type: application/json" \\
  -d '{{"email": "{TEST_EMAIL}", "password": "{TEST_PASSWORD}"}}'

# 2. 用 token 发送消息（替换 YOUR_TOKEN）
curl -X POST "{BASE_URL}/api/secure-chat" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -d '{{"question": "你好"}}'

# 3. 获取会话列表
curl -X GET "{BASE_URL}/api/secure-chat/chats" \\
  -H "Authorization: Bearer YOUR_TOKEN"

# 4. 无 token 访问（应该失败）
curl -X POST "{BASE_URL}/api/secure-chat" \\
  -H "Content-Type: application/json" \\
  -d '{{"question": "你好"}}'

# 5. 错误 token 访问（应该失败）
curl -X POST "{BASE_URL}/api/secure-chat" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer invalid_token" \\
  -d '{{"question": "你好"}}'
"""
    print(commands)


if __name__ == "__main__":
    print_manual_test_commands()
