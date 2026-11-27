import hashlib
import json

from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from src.ingestion.fetcher import fetch_page
from src.ingestion.parser import parse_document
from src.ingestion.cleaner import clean_markdown
from src.ingestion.chunker import create_chunks


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def canonicalize_url(url: str) -> str:
    parts = urlsplit(url)

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/") or "/",
        parts.query,
        "",  # Remove URL fragment
    ))


def generate_document_id(url: str) -> str:
    canonical_url = canonicalize_url(url)

    digest = hashlib.sha256(
        canonical_url.encode("utf-8")
    ).hexdigest()

    return f"doc_{digest[:16]}"


def generate_content_hash(content: str) -> str:
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def save_document(document, html: str, chunks: list) -> None:

    raw_dir = PROJECT_ROOT / "data" / "raw"
    processed_dir = PROJECT_ROOT / "data" / "processed"
    chunks_dir = PROJECT_ROOT / "data" / "chunks"

    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    document_id = document.document_id

    # Save original HTML
    (raw_dir / f"{document_id}.html").write_text(
        html,
        encoding="utf-8",
    )

    # Save cleaned Markdown
    (processed_dir / f"{document_id}.md").write_text(
        document.content,
        encoding="utf-8",
    )

    # Save document metadata
    metadata = asdict(document)
    metadata.pop("content")

    (processed_dir / f"{document_id}.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Save chunks as JSONL
    chunks_path = chunks_dir / f"{document_id}.jsonl"

    with chunks_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(
                json.dumps(
                    asdict(chunk),
                    ensure_ascii=False,
                ) + "\n"
            )


def ingest_url(url: str, source_name: str) -> dict:

    print(f"\nFetching: {url}")

    # 1. Fetch
    fetch_result = fetch_page(url)

    print("Fetching completed.")

    # 2. Parse
    document = parse_document(
        html=fetch_result.html,
        source_url=fetch_result.final_url,
        source_name=source_name,
    )

    print(f"Parsed document: {document.title}")

    # 3. Clean
    document.content = clean_markdown(document.content)

    # 4. Generate stable identifiers
    document.document_id = generate_document_id(
        document.source_url
    )

    document.content_hash = generate_content_hash(
        document.content
    )

    # 5. Chunk
    chunks = create_chunks(document)

    print(f"Generated {len(chunks)} chunks.")

    # 6. Persist
    save_document(
        document=document,
        html=fetch_result.html,
        chunks=chunks,
    )

    print("Documents saved successfully.")

    return {
        "document_id": document.document_id,
        "title": document.title,
        "source_url": document.source_url,
        "content_hash": document.content_hash,
        "character_count": len(document.content),
        "chunk_count": len(chunks),
    }