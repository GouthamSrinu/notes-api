from langchain_openai import OpenAIEmbeddings
from app.core.config import get_settings
from langchain_core.documents import Document
from langchain_chroma import Chroma
from scripts.module5_rag_aipart import answer_chain

settings=get_settings()

embeddings = OpenAIEmbeddings(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="nomic-embed",
    check_embedding_ctx_length=False
)

notes = [
    Document(page_content="Need to send the budget report to Sarah by Friday.", metadata={"note_id": 1}),
    Document(page_content="Book the conference room for Monday's review.", metadata={"note_id": 2}),
    Document(page_content="Grocery list: eggs, spinach, oat milk, coffee beans.", metadata={"note_id": 3}),
    Document(page_content="Workout plan for the week: legs Monday, back Wednesday, rest Friday.", metadata={"note_id": 4}),
    Document(page_content="Quarterly budget review meeting moved from Wednesday to Thursday because Sarah is out.", metadata={"note_id": 5}),
]

vector_store = Chroma.from_documents(documents=notes, embedding=embeddings)


if __name__=="__main__":
    query="What's the weather like tomorrow?"
    results = vector_store.similarity_search_with_score(query, k=2)
    for doc, score in results:
        print(f"[{score:.4f}] {doc.page_content}")

    context = "\n".join(f"- {doc.page_content}"for doc, _score in results)
    answer = answer_chain.invoke({"context":context, "question":query})
    print("answer: ", answer.content)