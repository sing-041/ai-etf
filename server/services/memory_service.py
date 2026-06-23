"""
记忆服务

提供对话历史加载功能，让 AI 具备上下文记忆能力。
从数据库加载历史消息，转换为 LLM 可用的格式。
"""
import logging
from typing import List, Optional

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from server.config.settings import SETTINGS
from server.storage.chat_repo import get_chat_repo

logger = logging.getLogger(__name__)


class MemoryService:
    """
    记忆服务

    负责从数据库加载对话历史，并转换为 LangChain 消息格式。
    """

    def __init__(self):
        self._chat_repo = None

    @property
    def chat_repo(self):
        if self._chat_repo is None:
            self._chat_repo = get_chat_repo()
        return self._chat_repo

    def load_chat_history(
        self,
        chat_id: str,
        max_messages: Optional[int] = None,
    ) -> List[BaseMessage]:
        """
        从数据库加载对话历史

        Args:
            chat_id: 会话 ID
            max_messages: 最大消息数量，None 则使用配置默认值

        Returns:
            LangChain 消息列表，按时间正序
        """
        if max_messages is None:
            max_messages = SETTINGS.MAX_HISTORY_MESSAGES

        try:
            raw_messages = self.chat_repo.get_messages(
                chat_id=chat_id,
                limit=max_messages,
            )

            if not raw_messages:
                logger.debug(f"会话 {chat_id} 没有历史消息")
                return []

            messages = self._convert_to_langchain_messages(raw_messages)

            logger.info(f"已加载 {len(messages)} 条历史消息: chat_id={chat_id}")

            return messages

        except Exception as e:
            logger.error(f"加载对话历史失败: {e}")
            return []

    def _convert_to_langchain_messages(
        self,
        raw_messages: List[dict],
    ) -> List[BaseMessage]:
        """
        将数据库消息转换为 LangChain 消息格式

        数据库格式: {"role": "user"/"assistant", "content": "..."}
        LangChain 格式: HumanMessage / AIMessage
        """
        messages = []

        for msg in raw_messages:
            role = msg.get("role", "")
            content = msg.get("content", "")

            if not content:
                continue

            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))

        return messages


# 全局单例
_memory_service: Optional[MemoryService] = None


def get_memory_service() -> MemoryService:
    """获取 MemoryService 单例"""
    global _memory_service
    if _memory_service is None:
        _memory_service = MemoryService()
    return _memory_service
