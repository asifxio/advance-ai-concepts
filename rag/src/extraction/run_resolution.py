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
        nargs="+",
        help="One or more extraction JSONL files",
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Output graph JSON path. Defaults to the input stem or corpus.json.",
    )

    args = parser.parse_args()
    input_paths = [PROJECT_ROOT / Path(value) for value in args.input]
    output_name = f"{input_paths[0].stem}.json" if len(input_paths) == 1 else "corpus.json"
    output_path = (
        PROJECT_ROOT / args.output
        if args.output is not None
        else PROJECT_ROOT / "data" / "resolved" / output_name
    )
    if output_path.resolve() in {path.resolve() for path in input_paths}:
        parser.error("--output must be different from the input files")

    resolver = EntityResolver()

    total_records = 0
    valid_records = 0
    total_entity_mentions = 0

    for input_path in input_paths:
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


"""
uv run python -m src.extraction.run_resolution --input $files --output data/resolved/corpus.json
"""