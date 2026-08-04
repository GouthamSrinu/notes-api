from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from app.core.config import get_settings
from langchain_core.prompts import ChatPromptTemplate


# baseModel sort locks in the fields and the shape of an object so we can constraint the data flow objects
class ActionItem(BaseModel):
    task:str
    done:bool = False


class ActionItemList(BaseModel):
    items: list[ActionItem]


settings = get_settings()

model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent",
)

#inside this prompt we do have to give any constraints related to the output ai will send as response.
# we will use structured outputs that will apply constraints on the output being genearted by the model
# at generation time so there is no possibility of the model generating out of shape objects.
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Extract every actionable task mentioned in this note. Ignore "
            "commentary, opinions, or background information that isn't "
            "something to actually do.",
        ),
        ("user", "{note_text}"),
    ]
)


#we do not need to add the parser to the pipeline because the with_structured_output comes with it 
chain = prompt | model.with_structured_output(ActionItemList)

if __name__ == "__main__":
    note_text = ("Had a good chat with the team today. Need to send the budget "
        "report to Sarah by Friday. Also really enjoyed the coffee this "
        "morning. Don't forget to book the conference room for Monday's "
        "review.")
    result = chain.invoke({"note_text":note_text})
    for item in result.items:
        print(f"- {item.task} (done: {item.done})")


