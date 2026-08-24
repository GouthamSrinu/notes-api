from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.core.config import get_settings

settings = get_settings()

model = ChatOpenAI(base_url=settings.ai_server_base_url, api_key=settings.ai_server_api_key, model="qwen3.5-4b-revised")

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

refactor_chain = refactor_prompt | model | StrOutputParser()

def refactor_text(text: str) -> str:
    return refactor_chain.invoke({"text": text})
