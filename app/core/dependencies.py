from functools import lru_cache

from app.infra.llm_client import AzureOpenAIClient
from app.services.chat_service import ChatService


@lru_cache(maxsize=1)
def get_llm_client() -> AzureOpenAIClient:
    return AzureOpenAIClient()


@lru_cache(maxsize=1)
def get_chat_service() -> ChatService:
    return ChatService(client=get_llm_client())
