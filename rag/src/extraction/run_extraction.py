import argparse
import json
from pathlib import Path

from src.extraction.entity_extractor import create_batch_extraction_chain, extract_batch
from src.extraction.model_factory import get_model_config
from src.extraction.normalizer import generate_id

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_chunks(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def save_results(records, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def extraction_cache_path(chunk_id, source_name, document_hash, model_config):
    # Keep existing valid cache entries reusable across the switch to batching.
    key = generate_id("extraction_v1", document_hash, chunk_id, source_name, model_config)
    return PROJECT_ROOT / "data/extraction_cache" / f"{key}.json"


def is_quota_error(error: Exception) -> bool:
    message = str(error).upper()
    return (
        getattr(error, "status_code", None) == 429
        or getattr(error, "code", None) == 429
        or "RESOURCE_EXHAUSTED" in message
        or "429" in message
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract one document in groups of chunks.")
    parser.add_argument("--chunks", required=True, type=Path, help="Input chunk JSONL")
    parser.add_argument("--limit", type=int, default=2, help="Process at most N chunks. Use 0 for all.")
    parser.add_argument("--batch-size", type=int, default=6, help="Maximum chunks per model request")
    args = parser.parse_args()
    if args.batch_size < 1 or args.limit < 0:
        parser.error("--batch-size must be positive and --limit must be non-negative")

    chunks = load_chunks(PROJECT_ROOT / args.chunks)
    if not chunks:
        parser.error("No chunks found")
    if args.limit:
        chunks = chunks[:args.limit]

    document_id = chunks[0]["document_id"]
    if any(chunk["document_id"] != document_id for chunk in chunks):
        parser.error("--chunks must contain chunks from one document")
    if len({chunk["chunk_id"] for chunk in chunks}) != len(chunks):
        parser.error("--chunks contains duplicate chunk IDs")
    metadata_path = PROJECT_ROOT / "data" / "processed" / f"{document_id}.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    source_name = metadata["source_name"]
    model_config = json.dumps(get_model_config(), sort_keys=True)

    records = {}
    pending = []
    cache_paths = {}
    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        path = extraction_cache_path(chunk_id, source_name, metadata["content_hash"], model_config)
        cache_paths[chunk_id] = path
        if path.is_file():
            record = json.loads(path.read_text(encoding="utf-8"))
            if record["validation"]["is_valid"]:
                print(f"Cache hit: {chunk_id}")
                records[chunk_id] = dict(record, status="valid")
                continue
        pending.append(chunk)

    def store(record):
        chunk_id = record["chunk_id"]
        records[chunk_id] = record
        if record["status"] == "valid":
            path = cache_paths[chunk_id]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")

    print(f"Source: {source_name}")
    print(f"Selected chunks: {len(chunks)}; cached: {len(records)}; uncached: {len(pending)}")
    output_path = PROJECT_ROOT / "data" / "extractions" / f"{document_id}.jsonl"
    quota_exhausted = False
    if pending:
        chain = create_batch_extraction_chain()
    for start in range(0, len(pending), args.batch_size):
        batch = pending[start:start + args.batch_size]
        print(f"Requesting {len(batch)} chunks in one call.")
        try:
            extracted = extract_batch(batch, source_name, chain)
            for record in extracted:
                store(record)

            feedback = {
                record["chunk_id"]: record["validation"]["errors"]
                for record in extracted if record["status"] == "invalid"
            }
            if feedback:
                retry_chunks = [chunk for chunk in batch if chunk["chunk_id"] in feedback]
                print(f"Retrying {len(retry_chunks)} invalid chunks with validation feedback.")
                for record in extract_batch(retry_chunks, source_name, chain, feedback=feedback):
                    store(record)
        except Exception as error:
            if is_quota_error(error):
                print(f"Provider quota reached. Stopping and saving progress. {error}")
                quota_exhausted = True
                break
            for chunk in batch:
                chunk_id = chunk["chunk_id"]
                if records.get(chunk_id, {}).get("status") != "valid":
                    records[chunk_id] = {
                        "chunk_id": chunk_id,
                        "document_id": document_id,
                        "status": "error",
                        "error": str(error),
                    }
            print(f"Extraction failed for batch: {error}")

    ordered = [records[chunk["chunk_id"]] for chunk in chunks if chunk["chunk_id"] in records]
    save_results(ordered, output_path)
    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"Total processed: {len(ordered)}")
    for label, status in (("Valid", "valid"), ("Invalid", "invalid"), ("Failed", "error")):
        print(f"{label}: {sum(record['status'] == status for record in ordered)}")
    print(f"Unprocessed: {len(chunks) - len(ordered)}")
    print(f"Output: {output_path}")
    if quota_exhausted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()


"""
uv run python -m src.extraction.run_extraction --chunks data/chunks/doc_7a3038a8184f6c10.jsonl --limit 0 --batch-size 6
uv run python -m src.extraction.run_extraction --chunks data/chunks/doc_96a1dcdf94e2ec17.jsonl --limit 0 --batch-size 6
uv run python -m src.extraction.run_extraction --chunks data/chunks/doc_a106cd5ebeea2961.jsonl --limit 0 --batch-size 6
"""