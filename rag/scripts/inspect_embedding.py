import json
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from src.vector_index import (
    DIMENSIONS,
    MODEL_NAME,
    connect,
    insert_chunk_batch,
    missing_chunks,
    source_metadata,
)

SAMPLES = {
    "chunk_386246ac5358b86f793f": "doc_7a3038a8184f6c10",
    "chunk_9a9fb8b9f57f6d5e0ce2": "doc_96a1dcdf94e2ec17",
}
QUESTIONS = (
    "What handles validation when I construct a Pydantic model?",
    "What is dependency injection in FastAPI?",
)


def load_chunk(chunk_id, document_id):
    path = Path("data/chunks") / f"{document_id}.jsonl"
    with path.open(encoding="utf-8") as file:
        for line in file:
            chunk = json.loads(line)
            if chunk["chunk_id"] == chunk_id:
                return chunk
    raise ValueError(f"{chunk_id} was not found in {path}")


def insert_missing_samples(conn, model):
    chunks = [load_chunk(chunk_id, doc_id) for chunk_id, doc_id in SAMPLES.items()]
    missing = missing_chunks(conn, chunks)
    if missing:
        insert_chunk_batch(conn, model, missing, *source_metadata(missing))


def rank_samples(conn, query_vector):
    return conn.execute(
        """
        SELECT chunk_id, section_path, embedding <=> %s::vector AS cosine_distance
        FROM chunk_embeddings
        WHERE embedding_model = %s AND chunk_id = ANY(%s)
        ORDER BY cosine_distance, chunk_id
        """,
        (json.dumps(query_vector), MODEL_NAME, list(SAMPLES)),
    ).fetchall()


def main():
    load_dotenv(".env")
    model = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)

    with connect() as conn:
        insert_missing_samples(conn, model)

        for question in QUESTIONS:
            query_vector = model.embed_query(
                question,
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=DIMENSIONS,
            )
            rows = rank_samples(conn, query_vector)
            if len(rows) != len(SAMPLES):
                raise RuntimeError("Both sample chunks must use the trial embedding model")
            print(f"\n{question}")
            for rank, (chunk_id, section_path, distance) in enumerate(rows, start=1):
                print(f"{rank}. {distance:.4f}  {chunk_id}  {' > '.join(section_path)}")


if __name__ == "__main__":
    main()
