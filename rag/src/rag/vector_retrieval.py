"""Retrieve PostgreSQL passages by cosine distance."""

import json
from dataclasses import dataclass
from math import isfinite

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from rag.vector_index import DIMENSIONS, MODEL_NAME

HNSW_TOP_K = """
    SELECT chunk_id, document_id, section_path, entity_ids, content,
           embedding <=> %s::vector AS cosine_distance
    FROM chunk_embeddings
    WHERE embedding_model = %s
    ORDER BY cosine_distance
    LIMIT %s
"""


@dataclass(frozen=True)
class VectorPassage:
    chunk_id: str
    document_id: str
    section_path: list[str]
    entity_ids: list[str]
    content: str
    cosine_distance: float


def configure_hnsw_search(conn, ef_search):
    """Prefer the ordered HNSW scan within the current transaction."""
    conn.execute("SET LOCAL enable_indexscan = on")
    conn.execute("SET LOCAL enable_seqscan = off")
    conn.execute("SET LOCAL enable_bitmapscan = off")
    conn.execute("SET LOCAL enable_sort = off")
    conn.execute("SELECT set_config('hnsw.ef_search', %s, true)", (str(ef_search),))


def _search_effort(k, ef_search):
    if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= 1000:
        raise ValueError("k must be an integer between 1 and 1000")
    if ef_search is None:
        ef_search = max(10, k)
    if not isinstance(ef_search, int) or isinstance(ef_search, bool) or not k <= ef_search <= 1000:
        raise ValueError("ef_search must be an integer between k and 1000")
    return ef_search


def retrieve_question_passages(conn, question: str, *, k=5, ef_search=None, embedder=None):
    """Embed a question and return ranked passages. An injected embedder must use MODEL_NAME."""
    ef_search = _search_effort(k, ef_search)
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Expected a non-empty question")
    if embedder is None:
        embedder = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)
    query_vector = embedder.embed_query(
        question, task_type="RETRIEVAL_QUERY", output_dimensionality=DIMENSIONS,
    )
    return retrieve_hnsw(conn, query_vector, k=k, ef_search=ef_search)


def retrieve_hnsw(conn, query_vector, *, k=5, ef_search=None):
    """Return up to k passages for a query embedded with MODEL_NAME."""
    ef_search = _search_effort(k, ef_search)
    if len(query_vector) != DIMENSIONS or not all(isfinite(value) for value in query_vector):
        raise ValueError(f"Expected a query embedding with {DIMENSIONS} finite values")
    if not any(query_vector):
        raise ValueError("Cosine search requires a nonzero query embedding")

    # Roll back search settings even when the caller already has an open transaction.
    with conn.transaction(force_rollback=True):
        configure_hnsw_search(conn, ef_search)
        rows = conn.execute(
            HNSW_TOP_K,
            (json.dumps(list(query_vector)), MODEL_NAME, k),
            prepare=False,
        ).fetchall()
    return [VectorPassage(*row) for row in rows]


def rank_passages(conn, query_vector, chunk_ids):
    return conn.execute(
        """
        SELECT chunk_id, section_path, embedding <=> %s::vector AS cosine_distance
        FROM chunk_embeddings
        WHERE embedding_model = %s AND chunk_id = ANY(%s)
        ORDER BY cosine_distance, chunk_id
        """,
        (json.dumps(query_vector), MODEL_NAME, list(chunk_ids)),
    ).fetchall()


