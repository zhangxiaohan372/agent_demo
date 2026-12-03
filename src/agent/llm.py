from typing import Optional
from langchain_openai import ChatOpenAI
from src.config import settings


def get_llm(temperature: float = 0.0) -> ChatOpenAI:
    """获取初始化的 OpenAI 兼容客户端"""
    if not settings.has_openai_key:
        raise ValueError(
            "未检测到有效的 OPENAI_API_KEY！\n"
            "请在 .env 文件中设置 OPENAI_API_KEY（以及可选的 OPENAI_BASE_URL、OPENAI_MODEL_NAME），"
            "或使用 mock 模式运行。"
        )

    kwargs = {
        "model": settings.openai_model_name,
        "api_key": settings.openai_api_key,
        "temperature": temperature,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url

    return ChatOpenAI(**kwargs)


def is_llm_ready() -> bool:
    """检查 LLM API Key 是否就绪"""
    return settings.has_openai_key
