import argparse
import json

from pathlib import Path

from src.extraction.entity_extractor import (
    create_extraction_chain,
    extract_chunk,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_chunks(path: Path) -> list[dict]:

    with path.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def save_results(records: list[dict], output_path: Path):

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                ) + "\n"
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--chunks",
        required=True,
        help="Path to the input JSONL chunk file",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=2,
        help="Maximum number of chunks to process. Use 0 for all.",
    )

    args = parser.parse_args()

    chunks_path = Path(args.chunks)

    if not chunks_path.is_absolute():
        chunks_path = PROJECT_ROOT / chunks_path

    chunks = load_chunks(chunks_path)

    if not chunks:
        raise ValueError("No chunks found.")

    if args.limit > 0:
        chunks = chunks[:args.limit]

    document_id = chunks[0]["document_id"]

    metadata_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / f"{document_id}.json"
    )

    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Document metadata not found: {metadata_path}"
        )

    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    source_name = metadata["source_name"]

    print(f"Source: {source_name}")
    print(f"Document ID: {document_id}")
    print(f"Chunks to process: {len(chunks)}")

    chain = create_extraction_chain()

    records = []

    for index, chunk in enumerate(chunks, start=1):

        print(
            f"\nProcessing chunk {index}/{len(chunks)}: "
            f"{chunk['chunk_id']}"
        )

        try:
            record = extract_chunk(
                chunk=chunk,
                source_name=source_name,
                chain=chain,
            )

            record["status"] = (
                "valid"
                if record["validation"]["is_valid"]
                else "invalid"
            )

            print(
                f"Entities: "
                f"{len(record['extraction']['entities'])}"
            )

            print(
                f"Relationships: "
                f"{len(record['extraction']['relationships'])}"
            )

            print(f"Status: {record['status']}")

            if record["validation"]["errors"]:
                print(
                    "Validation errors:",
                    record["validation"]["errors"],
                )

        except Exception as error:

            record = {
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "status": "error",
                "error": str(error),
            }

            print(f"Extraction failed: {error}")

        records.append(record)

    output_path = (
        PROJECT_ROOT
        / "data"
        / "extractions"
        / f"{document_id}.jsonl"
    )

    save_results(records, output_path)

    valid = sum(r["status"] == "valid" for r in records)
    invalid = sum(r["status"] == "invalid" for r in records)
    failed = sum(r["status"] == "error" for r in records)

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"Total processed: {len(records)}")
    print(f"Valid: {valid}")
    print(f"Invalid: {invalid}")
    print(f"Failed: {failed}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()