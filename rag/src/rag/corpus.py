"""Read the saved chunk records shared by ingestion and evaluation."""

import json
from pathlib import Path


def load_corpus():
    chunks = []
    seen = set()
    for path in sorted(Path("data/chunks").glob("doc_*.jsonl")):
        with path.open(encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                chunk = json.loads(line)
                chunk_id = chunk["chunk_id"]
                if chunk_id in seen:
                    raise ValueError(f"Duplicate chunk ID: {chunk_id}")
                seen.add(chunk_id)
                chunks.append(chunk)
    if not chunks:
        raise ValueError("No corpus chunks found. Run from the rag project directory.")
    return chunks
