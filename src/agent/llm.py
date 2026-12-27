from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel


def get_llm(provider: str, model: str) -> BaseChatModel:
    options = {}
    if provider == "mistralai" and model in {
        "mistral-5-0-flash", "mistral-5-flash"}:
        options["temperature"] = 1.0

    return init_chat_model(
        model=model,
        model_provider=provider,
        max_retries=0,
        timeout=30,
        max_tokens=8000,
        **options,
    )
