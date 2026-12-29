import argparse
import json
from statistics import mean, median

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from scripts.evaluate_exact_retrieval import (
    CUTOFFS,
    fetch_ranked,
    load_evaluation,
    rank_corpus,
    recall_at_k,
)
from src.vector_index import DIMENSIONS, MODEL_NAME, connect, missing_chunks

INDEX_NAME = "chunk_embeddings_cosine_hnsw_idx"
CREATE_INDEX = """
    CREATE INDEX IF NOT EXISTS chunk_embeddings_cosine_hnsw_idx
    ON chunk_embeddings USING hnsw (embedding vector_cosine_ops)
"""
RANK_HNSW = """
    SELECT chunk_id
    FROM chunk_embeddings
    WHERE embedding_model = %s AND chunk_id = ANY(%s)
    ORDER BY embedding <=> %s::vector
    LIMIT %s
"""


def plan_nodes(plan):
    yield plan
    for child in plan.get("Plans", []):
        yield from plan_nodes(child)


def rank_hnsw(conn, query_vector, corpus_ids, ef_search, *, check_plan_only=False, timings=None):
    params = (MODEL_NAME, corpus_ids, json.dumps(query_vector), max(CUTOFFS))
    with conn.transaction():
        # A primary-key scan followed by a sort can still win on this tiny corpus.
        conn.execute("SET LOCAL enable_indexscan = on")
        conn.execute("SET LOCAL enable_seqscan = off")
        conn.execute("SET LOCAL enable_bitmapscan = off")
        conn.execute("SET LOCAL enable_sort = off")
        conn.execute("SELECT set_config('hnsw.ef_search', %s, true)", (str(ef_search),))
        plan = conn.execute("EXPLAIN (FORMAT JSON) " + RANK_HNSW, params).fetchone()[0]
        nodes = list(plan_nodes(plan[0]["Plan"]))
        if not any(node.get("Index Name") == INDEX_NAME for node in nodes):
            steps = " -> ".join(
                f"{node['Node Type']} [{node['Index Name']}]"
                if "Index Name" in node else node["Node Type"]
                for node in nodes
            )
            raise RuntimeError(
                f"Expected HNSW index {INDEX_NAME} at ef_search={ef_search}. "
                f"PostgreSQL chose: {steps}"
            )
        if check_plan_only:
            return []
        return fetch_ranked(conn, RANK_HNSW, params, timings)


def main():
    parser = argparse.ArgumentParser(description="Compare HNSW against exact cosine retrieval.")
    parser.add_argument("--create-index", action="store_true", help="Create the local HNSW index, then exit.")
    parser.add_argument("--check-plan", action="store_true", help="Check the HNSW plan without embedding questions.")
    parser.add_argument("--ef-search", type=int, nargs="+", default=[10, 20, 40])
    args = parser.parse_args()
    if any(not max(CUTOFFS) <= value <= 1000 for value in args.ef_search):
        parser.error(f"--ef-search values must be between {max(CUTOFFS)} and 1000")
    settings = list(dict.fromkeys(args.ef_search))
    load_dotenv(".env")

    if args.create_index:
        with connect() as conn:
            conn.execute(CREATE_INDEX)
        print(f"Index ready: {INDEX_NAME}")
        return

    cases, chunks, corpus_ids = load_evaluation()
    scores = {"exact": {k: [] for k in CUTOFFS}}
    scores.update({setting: {k: [] for k in CUTOFFS} for setting in settings})
    overlap = {setting: {k: [] for k in CUTOFFS} for setting in settings}
    timings = {mode: [] for mode in scores}

    with connect() as conn:
        conn.autocommit = True
        missing = missing_chunks(conn, chunks)
        if missing:
            raise RuntimeError(f"Load the {len(missing)} missing corpus embeddings first.")
        # Check the plan before sending the first embedding request.
        for setting in settings:
            rank_hnsw(conn, [1.0] * DIMENSIONS, corpus_ids, setting, check_plan_only=True)
            print(f"Verified HNSW plan at ef_search={setting}: {INDEX_NAME}")
        if args.check_plan:
            return
        model = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)
        for case in cases:
            vector = model.embed_query(
                case["question"],
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=DIMENSIONS,
            )
            exact = rank_corpus(conn, vector, corpus_ids, timings=timings["exact"])
            relevant = set(case["relevant_chunk_ids"])
            print(f"{case['id']} exact: {', '.join(exact)}")
            for k in CUTOFFS:
                scores["exact"][k].append(recall_at_k(exact, relevant, k))
            for setting in settings:
                ranked = rank_hnsw(conn, vector, corpus_ids, setting, timings=timings[setting])
                print(f"  ef_search={setting}: {', '.join(ranked)}")
                for k in CUTOFFS:
                    scores[setting][k].append(recall_at_k(ranked, relevant, k))
                    overlap[setting][k].append(recall_at_k(ranked, set(exact[:k]), k))

    print("\nSearch             k  Label recall  Exact overlap")
    for mode, cutoffs in scores.items():
        name = "Exact" if mode == "exact" else f"HNSW ef={mode}"
        for k, values in cutoffs.items():
            agreement = "-" if mode == "exact" else f"{mean(overlap[mode][k]):.3f}"
            print(f"{name:<18} {k}  {mean(values):>12.3f}  {agreement:>13}")

    print("\nMedian warm SQL round-trip latency (ms)")
    for mode, samples in timings.items():
        name = "Exact" if mode == "exact" else f"HNSW ef={mode}"
        print(f"{name:<18} {median(samples):.3f} ({len(samples)} runs)")


if __name__ == "__main__":
    main()


"""
uv run python -m scripts.compare_hnsw --create-index
uv run python -m scripts.compare_hnsw
"""
