import argparse
import json

from pathlib import Path

from src.extraction.entity_resolver import EntityResolver

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
        help="Path to extraction JSONL file",
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    if not input_path.is_absolute():
        input_path = PROJECT_ROOT / input_path

    resolver = EntityResolver()

    total_records = 0
    valid_records = 0
    total_entity_mentions = 0

    with input_path.open(
        "r",
        encoding="utf-8",
    ) as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            total_records += 1

            if record.get("status") != "valid":
                continue

            valid_records += 1

            total_entity_mentions += len(record["extraction"]["entities"])

            document_id = record["document_id"]

            metadata_path = PROJECT_ROOT / "data" / "processed" / f"{document_id}.json"

            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

            resolver.process_record(
                record=record,
                source_name=metadata["source_name"],
            )

    graph = resolver.get_graph()

    output_path = PROJECT_ROOT / "data" / "resolved" / f"{input_path.stem}.json"

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        graph.model_dump_json(indent=2),
        encoding="utf-8",
    )

    print("\n====== ENTITY RESOLUTION SUMMARY ======")

    print(f"Processed records: {total_records}")

    print(f"Valid records: {valid_records}")

    print(f"Entity mentions: {total_entity_mentions}")

    print(f"Unique entities: {len(graph.entities)}")

    print(f"Merged mentions: " f"{total_entity_mentions - len(graph.entities)}")

    print(f"Unique relationships: " f"{len(graph.relationships)}")

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
