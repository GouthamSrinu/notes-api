from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from app.core.config import get_settings
from langchain_core.prompts import ChatPromptTemplate

class FlashCard(BaseModel):
    question:str
    answer:str

class FlashCardList(BaseModel):
    items: list[FlashCard]

settings = get_settings()

model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent"
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Generate a list of flash cards with questions and their corresponding correct answers."
        "do not make them very long and keep the words less than 25."
    ),(
        "user",
        "{note_text}"
    )
])

chain = prompt | model.with_structured_output(FlashCardList)

if __name__ == "__main__":
    note_text="Bees are flying insects of the clade Anthophila, best known for their critical role in global pollination and complex social structures. Within a typical eusocial colony, a strict caste system divides labor among a single fertile queen responsible for reproduction, thousands of sterile female worker bees that maintain and guard the hive, and male drones whose sole purpose is mating. These insects rely on highly sophisticated communication systems, most notably the waggle dance—a figure-eight movement used by foragers to precisely share the distance and direction of food sources—alongside chemical pheromones that regulate colony behavior. Over millions of years of coevolution with flowering plants, bees have developed specialized anatomical adaptations, such as branched body hairs and pollen baskets on their hind legs, making them some of the most efficient and ecologically vital pollinators on Earth."
    resultset=chain.invoke({"note_text":note_text})
    # print(resultset)
    for item in resultset.items:
        print(f"- {item.question} (answer:{item.answer})")
