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


prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "based on the text given, generate a 3-6 word title for it."
        " reply with only the title."
        " no quotes, no trailing punctuation, no explanation."
     ),(
         "user",
         "{note_text}"
     )
])


parser=StrOutputParser()

chain = prompt | model | parser

def generate_title(text: str) -> str:
    return chain.invoke({"note_text":text})

if __name__ == "__main__":
    note_text="The term hat-trick originated in Encyclopædia Britannica cricket in 1858 when bowler H.H. Stephenson took three wickets on three consecutive balls, and the grateful fans collected money to buy him a brand-new hat as a special reward."
    print(generate_title(note_text))