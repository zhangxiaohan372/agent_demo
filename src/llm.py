from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from src.config import settings


def get_llm(temperature: Optional[float] = None) -> BaseChatModel:
    """获取初始化的大模型客户端（支持 Gemini 原生与 OpenAI 兼容接口）"""
    if settings.has_gemini_key:
        kwargs = {
            "model": settings.gemini_model_name,
            "api_key": settings.gemini_api_key,
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        return ChatGoogleGenerativeAI(**kwargs)

    if settings.has_openai_key:
        kwargs = {
            "model": settings.openai_model_name,
            "api_key": settings.openai_api_key,
            "temperature": 0.0 if temperature is None else temperature,
        }
        if settings.openai_base_url:
            kwargs["base_url"] = settings.openai_base_url
        return ChatOpenAI(**kwargs)

    raise ValueError(
        "未检测到有效的大模型 API Key！\n"
        "请在 .env 文件中设置 GEMINI_API_KEY（推荐）或 OPENAI_API_KEY。"
    )


def extract_message_text(message) -> str:
    """兼容不同模型返回的消息内容（纯字符串或多模态内容块列表）"""
    if hasattr(message, "text") and isinstance(message.text, str):
        return message.text
    content = message.content if hasattr(message, "content") else message
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))
        return "".join(parts)
    return str(content)


def is_llm_ready() -> bool:
    """检查 LLM API Key 是否就绪"""
    return settings.has_llm_key
