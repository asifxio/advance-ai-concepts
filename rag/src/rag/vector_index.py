"""Storage operations for the PostgreSQL passage index."""

import json
import os
from collections import defaultdict
from pathlib import Path

import psycopg

MODEL_NAME = "gemini-embedding-001"
DIMENSIONS = 768


def connect():
    return psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="rag",
        user="rag",
        password=os.environ["RAG_POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def missing_chunks(conn, chunks):
    existing = dict(conn.execute(
        """
        SELECT chunk_id, embedding_model
        FROM chunk_embeddings
        WHERE chunk_id = ANY(%s)
        """,
        ([chunk['chunk_id'] for chunk in chunks],),
    ).fetchall())
    for chunk_id, model_name in existing.items():
        if model_name != MODEL_NAME:
            raise ValueError(f"{chunk_id} uses {model_name}; expected {MODEL_NAME}")

    return [chunk for chunk in chunks if chunk["chunk_id"] not in existing]


def source_metadata(chunks):
    graph = json.loads(Path("data/resolved/corpus.json").read_text(encoding="utf-8"))
    entity_ids_by_chunk = defaultdict(list)
    for entity in graph["entities"]:
        for chunk_id in entity["source_chunk_ids"]:
            entity_ids_by_chunk[chunk_id].append(entity["entity_id"])

    dates = {}
    for document_id in sorted({chunk["document_id"] for chunk in chunks}):
        path = Path("data/processed") / f"{document_id}.json"
        dates[document_id] = json.loads(path.read_text(encoding="utf-8"))["published_date"]
    return dates, entity_ids_by_chunk


def insert_chunk_batch(conn, model, chunks, dates, entity_ids_by_chunk):
    vectors = model.embed_documents(
        [chunk["content"] for chunk in chunks],
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=DIMENSIONS,
    )
    inserted = 0
    for chunk, vector in zip(chunks, vectors, strict=True):
        if len(vector) != DIMENSIONS:
            raise ValueError(f"{chunk['chunk_id']} returned {len(vector)} dimensions")
        result = conn.execute(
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
                dates[chunk["document_id"]],
                entity_ids_by_chunk.get(chunk["chunk_id"], []),
                chunk["content"],
                json.dumps(vector),
                MODEL_NAME,
            ),
        )
        inserted += result.rowcount
    return inserted
