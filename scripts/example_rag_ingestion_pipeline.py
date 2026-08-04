"""Example RAG ingestion pipeline -- NOT runnable yet.

This is a conceptual preview for the future RAG module (chunking notes,
embedding them, storing them in a vector DB), written to answer a question
about pipeline shape during Module 2. It requires packages we haven't
installed (langchain-text-splitters, langchain-postgres) and a pgvector-
enabled Postgres database we haven't set up, so it will NOT run as-is.

The key idea: this pipeline runs whenever a note is created/edited -- NOT
per user query. It has no chat model involved at all; its only job is to
turn note text into searchable vectors sitting in a database.
"""

from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings

settings = get_settings()

# New station: breaks a long note into overlapping chunks small enough for
# the embedding model to meaningfully represent. chunk_overlap keeps a bit
# of shared text between consecutive chunks so a sentence split across a
# chunk boundary isn't completely lost from either piece's context.
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# New station: turns text into a vector (a list of numbers representing
# meaning). Whatever model generates vectors here MUST be the exact same
# model used at query time in the retrieval pipeline -- two different
# embedding models produce vectors that aren't comparable to each other.
embeddings = OpenAIEmbeddings(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent",
)

# New station: the vector database connection itself. PGVector is
# LangChain's wrapper around Postgres + the pgvector extension -- it
# handles storing each chunk's text, its embedding, and any metadata
# (like which note it came from) as rows in a table it manages.
vector_store = PGVector(
    embeddings=embeddings,
    connection=settings.database_url,
    collection_name="notes",
)


def ingest_note(note_text: str, note_id: int) -> None:
    """Call this whenever a note is created or edited -- not per query."""
    chunks = splitter.split_text(note_text)
    # One metadata dict per chunk, all pointing back to the same note_id,
    # so a retrieved chunk can be traced back to which note it came from.
    vector_store.add_texts(chunks, metadatas=[{"note_id": note_id}] * len(chunks))


if __name__ == "__main__":
    ingest_note(
        "Meeting moved to Thursday because Sarah is out. Budget numbers "
        "need to be finalized before the meeting.",
        note_id=42,
    )
