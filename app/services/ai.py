from functools import lru_cache

import openai
from fastapi import HTTPException, status
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.schemas.ai import AiModel

settings = get_settings()

refactor_prompt = ChatPromptTemplate([
    (
        "system",
        "Rewrite the given text to be clearer and more concise, without "
        "changing its meaning. Reply with only the rewritten text -- no "
        "commentary, no quotation marks.",
    ),(
        "user","{text}"
    )
])


@lru_cache
def get_chat_model(model: AiModel) -> ChatOpenAI:
    # One client per model, built on first use and reused across requests.
    # gpt-oss models think in hidden "reasoning" tokens, billed as output,
    # before answering. A rewrite needs little of that, and "low" cut output
    # tokens by ~70% in testing. Qwen doesn't accept this setting.
    extra = {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}
    return ChatOpenAI(base_url=settings.groq_base_url, api_key=settings.groq_api_key, model=model, **extra)


def refactor_text(text: str, model: AiModel) -> str:
    chain = refactor_prompt | get_chat_model(model) | StrOutputParser()
    try:
        return chain.invoke({"text": text}).strip()
    except openai.RateLimitError:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="AI rate limit reached, try again in a moment.")
    except openai.APIError as error:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"AI provider error: {error.message}")
