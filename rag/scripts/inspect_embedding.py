import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

MODEL_NAME = "gemini-embedding-001"
DIMENSIONS = 768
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
    existing = dict(conn.execute(
        """
        SELECT chunk_id, embedding_model
        FROM chunk_embeddings
        WHERE chunk_id = ANY(%s)
        """,
        (list(SAMPLES),),
    ).fetchall())
    for chunk_id, model_name in existing.items():
        if model_name != MODEL_NAME:
            raise ValueError(f"{chunk_id} uses {model_name}; expected {MODEL_NAME}")

    missing = [
        load_chunk(chunk_id, document_id)
        for chunk_id, document_id in SAMPLES.items()
        if chunk_id not in existing
    ]
    if not missing:
        return

    graph = json.loads(Path("data/resolved/corpus.json").read_text(encoding="utf-8"))
    vectors = model.embed_documents(
        [chunk["content"] for chunk in missing],
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=DIMENSIONS,
    )
    for chunk, vector in zip(missing, vectors, strict=True):
        document_path = Path("data/processed") / f"{chunk['document_id']}.json"
        document = json.loads(document_path.read_text(encoding="utf-8"))
        entity_ids = [
            entity["entity_id"]
            for entity in graph["entities"]
            if chunk["chunk_id"] in entity["source_chunk_ids"]
        ]
        conn.execute(
            """
            INSERT INTO chunk_embeddings (
                chunk_id, document_id, chunk_index, section_path,
                document_date, entity_ids, content, embedding, embedding_model
            )
            VALUES (%s, %s, %s, %s, %s::date, %s, %s, %s::vector, %s)
            ON CONFLICT (chunk_id) DO NOTHING
            """,
            (
                chunk["chunk_id"],
                chunk["document_id"],
                chunk["chunk_index"],
                chunk["section_path"],
                document["published_date"],
                entity_ids,
                chunk["content"],
                json.dumps(vector),
                MODEL_NAME,
            ),
        )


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

    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="rag",
        user="rag",
        password=os.environ["RAG_POSTGRES_PASSWORD"],
    ) as conn:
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
