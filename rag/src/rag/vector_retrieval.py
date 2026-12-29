"""Rank selected PostgreSQL passages by cosine distance."""

import json

from rag.vector_index import MODEL_NAME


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
