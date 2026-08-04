"""Example RAG retrieval pipeline -- NOT runnable yet.

Companion to example_rag_ingestion_pipeline.py, written to answer a question
about pipeline shape during Module 2. Requires the same not-yet-installed
packages and vector DB as the ingestion pipeline, plus the vector_store
object it builds -- this file assumes that object already exists and has
notes ingested into it.

Unlike ingestion, this pipeline runs once per user query, and ends in the
same prompt | model | parser shape from Module 2 -- the new stations only
sit *before* that familiar shape, to fetch relevant context first.
"""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from scripts.example_rag_ingestion_pipeline import vector_store

settings = get_settings()

model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent",
)

# New station: wraps the vector store's similarity search as a
# chain-compatible piece. search_kwargs={"k": 4} means "give me the 4
# most similar chunks to whatever question comes in."
retriever = vector_store.as_retriever(search_kwargs={"k": 4})


def format_docs(docs) -> str:
    """The retriever's output is a list of Document objects (page_content +
    metadata), not plain text -- the prompt template needs a plain string.
    This joins each chunk's text with a blank line between them, so the
    model can tell where one retrieved chunk (possibly from an unrelated
    note) ends and the next begins."""
    return "\n\n".join(doc.page_content for doc in docs)


prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Answer using only the provided context. If the answer isn't "
            "in the context, say so -- do not guess.",
        ),
        ("user", "Context:\n{context}\n\nQuestion: {question}"),
    ]
)

parser = StrOutputParser()

# The new LCEL idea: a dict as the *first* thing in a chain runs both its
# values in parallel against the same input, then merges their results into
# one dict -- which becomes the input to the next station (prompt).
# RunnablePassthrough() means "don't transform this value, hand the
# original input straight through unchanged" -- it's how the raw question
# reaches the prompt unchanged, while *also* being fed into the retriever.
rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | model
    | parser
)


def ask(question: str) -> str:
    return rag_chain.invoke(question)


if __name__ == "__main__":
    print(ask("What did I decide about the budget meeting?"))
