import json
from pathlib import Path
from statistics import mean
from time import perf_counter

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from rag.corpus import load_corpus
from rag.vector_index import DIMENSIONS, MODEL_NAME, connect, missing_chunks

CUTOFFS = (1, 3, 5)
TIMED_REPEATS = 5


def recall_at_k(ranked_ids, relevant_ids, k):
    return len(set(ranked_ids[:k]) & relevant_ids) / len(relevant_ids)


def fetch_ranked(conn, sql, params, timings=None):
    rows = conn.execute(sql, params, prepare=False).fetchall()
    if timings is not None:
        for _ in range(TIMED_REPEATS):
            start = perf_counter()
            conn.execute(sql, params, prepare=False).fetchall()
            timings.append((perf_counter() - start) * 1000)
    return [row[0] for row in rows]


def rank_corpus(conn, query_vector, corpus_ids, *, timings=None):
    return fetch_ranked(
        conn,
        """
        WITH distances AS MATERIALIZED (
            SELECT chunk_id, embedding <=> %s::vector AS cosine_distance
            FROM chunk_embeddings
            WHERE embedding_model = %s AND chunk_id = ANY(%s)
        )
        SELECT chunk_id
        FROM distances
        ORDER BY cosine_distance, chunk_id
        LIMIT %s
        """,
        (json.dumps(query_vector), MODEL_NAME, corpus_ids, max(CUTOFFS)),
        timings,
    )


def load_evaluation():
    seed_path = Path(__file__).with_name("exact_retrieval_seed.json")
    cases = json.loads(seed_path.read_text(encoding="utf-8"))
    chunks = load_corpus()
    corpus_ids = [chunk["chunk_id"] for chunk in chunks]
    corpus_id_set = set(corpus_ids)
    for case in cases:
        relevant = set(case["relevant_chunk_ids"])
        if not relevant or not relevant <= corpus_id_set:
            raise ValueError(f"{case['id']} needs valid relevance labels from the corpus")
    return cases, chunks, corpus_ids


def main():
    load_dotenv(".env")
    cases, chunks, corpus_ids = load_evaluation()

    with connect() as conn:
        missing = missing_chunks(conn, chunks)
        if missing:
            raise RuntimeError(f"Load the {len(missing)} missing corpus embeddings first.")

        model = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)
        scores = {k: [] for k in CUTOFFS}
        for case in cases:
            query_vector = model.embed_query(
                case["question"],
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=DIMENSIONS,
            )
            ranked_ids = rank_corpus(conn, query_vector, corpus_ids)
            relevant = set(case["relevant_chunk_ids"])
            print(case["id"])
            for rank, chunk_id in enumerate(ranked_ids, start=1):
                label = " (labeled relevant)" if chunk_id in relevant else ""
                print(f"  {rank}. {chunk_id}{label}")
            for k in CUTOFFS:
                scores[k].append(recall_at_k(ranked_ids, relevant, k))

    for k, values in scores.items():
        print(f"Mean Recall@{k}: {mean(values):.3f} ({len(values)} questions)")


if __name__ == "__main__":
    main()
