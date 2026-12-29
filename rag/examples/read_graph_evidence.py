"""Look up supporting graph evidence for a named entity."""

from dotenv import dotenv_values
from neo4j import GraphDatabase

from rag.graph_retrieval import read_provides_evidence


def main():
    password = dotenv_values(".env")["NEO4J_PASSWORD"]
    entity_name = input("Entity name: ").strip()
    with GraphDatabase.driver(
        "bolt://127.0.0.1:7687", auth=("neo4j", password)
    ) as driver:
        records = read_provides_evidence(driver, entity_name)

    if not records:
        print("No supporting evidence found.")
        return

    for record in records:
        print(f"{record['source']} → {record['relationship']} → {record['target']}")
        print(f"Quote: {record['quote']}")
        print(f"Source chunk: {record['chunk_id']}")

    last_record = records[-1]
    print(
        f"Answer: {last_record['source']} provides {last_record['target']} "
        f"[{last_record['chunk_id']}]"
    )


if __name__ == "__main__":
    main()
