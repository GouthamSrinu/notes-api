from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from app.core.config import get_settings

settings = get_settings()

model=ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent"
)

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "you {direction} the note's by 50% words. Reply with only the rephrase text -- "
            "no preamble, no explanation."
        ),(
            "user",
            "{note_text}"
        )
    ]
)

parser=StrOutputParser()

chain = prompt | model | parser

def expand(note_text: str) -> str:
    return chain.invoke({"direction": "expand", "note_text": note_text})


def contract(note_text: str) -> str:
    return chain.invoke({"direction": "contract", "note_text": note_text})


if __name__ == "__main__":
    note_text = "The meeting was rescheduled to Thursday from Wednesday due to Sarah's absence, and we need to finalize the budget beforehand."
    print(contract(note_text))
    print(expand(note_text))
