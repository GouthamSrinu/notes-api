from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import get_settings



model = ChatOpenAI(
    base_url=get_settings().ai_server_base_url,
    api_key=get_settings().ai_server_api_key,
    model="qwen2.5-agent"
)

answer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
             "Answer the question using only the notes given below as context. "
            "If the notes don't contain the answer, say so.\n\nNotes:\n{context}"
        ),
        (
            "user",
            "{question}"
        )
    ]
)

answer_chain = answer_prompt | model