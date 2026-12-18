from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel


def get_llm(provider: str, model: str) -> BaseChatModel:
    return init_chat_model(
        model=model,
        model_provider=provider,
        max_retries=0,
        timeout=30,
        max_tokens=2500,
    )
