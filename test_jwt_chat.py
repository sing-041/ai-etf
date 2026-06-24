"""
测试 JWT 认证的对话 API

使用 Supabase Auth 登录并测试对话功能。
"""
import requests
import json

# ========== 配置 ==========
BASE_URL = "http://localhost:8000"
EMAIL = "test@example.com"  # 替换为你的测试邮箱
PASSWORD = "your_password"  # 替换为你的测试密码


def login_and_get_token():
    """登录获取 JWT token"""
    print("1. 登录获取 token...")
    resp = requests.post(
        f"{BASE_URL}/api/secure-chat/login",
        json={"email": EMAIL, "password": PASSWORD}
    )

    if resp.status_code != 200:
        print(f"   ❌ 登录失败: {resp.status_code} - {resp.text}")
        return None

    data = resp.json()
    print(f"   ✅ 登录成功!")
    print(f"   user_id: {data['user_id']}")
    print(f"   token: {data['access_token'][:20]}...")
    return data["access_token"]


def send_message(token: str, question: str, chat_id: str = None):
    """发送消息（流式响应）"""
    print(f"\n2. 发送消息: '{question}'")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    payload = {"question": question}
    if chat_id:
        payload["chat_id"] = chat_id

    resp = requests.post(
        f"{BASE_URL}/api/secure-chat",
        headers=headers,
        json=payload,
        stream=True
    )

    if resp.status_code != 200:
        print(f"   ❌ 请求失败: {resp.status_code} - {resp.text}")
        return None

    print("   ✅ 开始接收流式响应:")
    full_response = ""
    for line in resp.iter_lines():
        if line:
            line = line.decode("utf-8")
            if line.startswith("data: "):
                data = line[6:]
                try:
                    event = json.loads(data)
                    if event.get("type") == "token":
                        content = event["data"]["content"]
                        print(content, end="", flush=True)
                        full_response += content
                    elif event.get("type") == "done":
                        print(f"\n   ✅ 完成! chat_id: {event['data']['chat_id']}")
                        return event['data']['chat_id']
                    elif event.get("type") == "error":
                        print(f"\n   ❌ 错误: {event['data']['message']}")
                        return None
                except json.JSONDecodeError:
                    pass
    return None


def list_chats(token: str):
    """获取会话列表"""
    print("\n3. 获取会话列表...")
    resp = requests.get(
        f"{BASE_URL}/api/secure-chat/chats",
        headers={"Authorization": f"Bearer {token}"}
    )

    if resp.status_code != 200:
        print(f"   ❌ 请求失败: {resp.status_code}")
        return

    data = resp.json()
    print(f"   ✅ 共 {data['total']} 个会话:")
    for chat in data["chats"][:5]:
        print(f"      - {chat['id'][:8]}... | {chat['title']}")


def main():
    print("=" * 50)
    print("JWT 认证对话 API 测试")
    print("=" * 50)

    # 1. 登录
    token = login_and_get_token()
    if not token:
        return

    # 2. 发送第一条消息（创建新会话）
    chat_id = send_message(token, "你好，请问 ETF 是什么？")
    if not chat_id:
        return

    # 3. 在同一会话中发送第二条消息（测试历史上下文）
    send_message(token, "能详细解释一下吗？", chat_id)

    # 4. 获取会话列表
    list_chats(token)

    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()
