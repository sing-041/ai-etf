"""
API 路由聚合器

将各子模块的路由聚合为一个统一的 router，供 app.py 注册。
每个子路由已自带 prefix，此处不再重复添加。

最终路径结构：
- /api/messages       → messages.py 的 POST ""（无认证，user_id 从请求体传入）
- /api/secure-chat    → secure_chat.py 的端点（需 JWT 认证，推荐生产使用）
- /api/upload         → upload.py 的 POST ""
- /api/test/hello     → test.py 的 GET "/hello"
"""
from fastapi import APIRouter

from . import upload, test, messages, secure_chat

router = APIRouter()
router.include_router(upload.router)
router.include_router(test.router)
router.include_router(messages.router)
router.include_router(secure_chat.router)

__all__ = ["upload", "test", "messages", "secure_chat", "router"]