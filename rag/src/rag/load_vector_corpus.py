"""Preview or load the saved corpus into the local vector store."""

import argparse
from itertools import batched

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from rag.corpus import load_corpus
from rag.vector_index import (
    MODEL_NAME,
    connect,
    insert_chunk_batch,
    missing_chunks,
    source_metadata,
)


def main():
    parser = argparse.ArgumentParser(description="Load the saved corpus into pgvector.")
    parser.add_argument("--apply", action="store_true", help="Embed and insert missing chunks.")
    parser.add_argument("--batch-size", type=int, default=6)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")

    load_dotenv(".env")
    chunks = load_corpus()

    with connect() as conn:
        missing = missing_chunks(conn, chunks)
        conn.commit()  # Finish the preflight transaction before writing batches.
        print(f"Corpus: {len(chunks)} | Reusable: {len(chunks) - len(missing)} | Missing: {len(missing)}")
        if not missing:
            return

        dates, entity_ids = source_metadata(missing)
        if not args.apply:
            print("Preview only. Use --apply to embed and insert the missing chunks.")
            return

        model = GoogleGenerativeAIEmbeddings(model=MODEL_NAME)
        inserted = 0
        for batch in batched(missing, args.batch_size):
            with conn.transaction():
                inserted += insert_chunk_batch(conn, model, batch, dates, entity_ids)
            print(f"Committed {inserted} new rows so far.", flush=True)

        remaining = missing_chunks(conn, chunks)
        if remaining:
            raise RuntimeError(f"{len(remaining)} corpus rows are still missing.")
        print(f"All {len(chunks)} corpus chunks have {MODEL_NAME} embeddings.")


if __name__ == "__main__":
    main()
