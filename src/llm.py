
from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import get_settings


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """Create and cache the configured language model."""

    settings = get_settings()
    provider = settings.llm_provider.lower().strip()

    if provider == "google":
        if (
            not settings.google_api_key
            or not settings.google_api_key.get_secret_value().strip()
        ):
            raise ValueError(
                "GOOGLE_API_KEY is missing from the configuration"
            )

        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            google_api_key=(
                settings.google_api_key.get_secret_value()
            ),
            max_retries=settings.llm_max_retries,
            timeout=settings.request_timeout,
        )

    raise ValueError(
        f"Unsupported LLM provider: {provider}"
    )
