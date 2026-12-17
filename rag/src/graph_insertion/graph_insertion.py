import argparse
import os
from pathlib import Path

from dotenv import dotenv_values
from neo4j import GraphDatabase, ManagedTransaction

from src.extraction.models import ResolvedGraph
from src.extraction.normalizer import generate_id

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GRAPH = PROJECT_ROOT / "data/resolved/doc_7a3038a8184f6c10.json"

WRITE_ENTITIES = """
UNWIND $entities AS entity
MERGE (e:Entity {entity_id: entity.entity_id})
SET e.name = entity.name,
    e.canonical_name = entity.canonical_name,
    e.entity_type = entity.entity_type,
    e.namespace = entity.namespace,
    e.aliases = entity.aliases,
    e.descriptions = entity.descriptions,
    e.source_chunk_ids = entity.source_chunk_ids
RETURN count(e) AS processed
"""

WRITE_RELATIONSHIPS = """
UNWIND $relationships AS relationship
MATCH (source:Entity {entity_id: relationship.source_entity_id})
MATCH (target:Entity {entity_id: relationship.target_entity_id})
MERGE (source)-[r:$(relationship.relationship_type) {
    relationship_id: relationship.relationship_id
}]->(target)
FOREACH (item IN relationship.evidence |
    MERGE (ev:Evidence {evidence_id: item.evidence_id})
    ON CREATE SET ev.relationship_id = r.relationship_id,
                  ev.chunk_id = item.chunk_id,
                  ev.document_id = item.document_id,
                  ev.quote = item.quote,
                  ev.confidence = item.confidence
)
RETURN count(r) AS processed
"""


def write_graph(tx: ManagedTransaction, graph: ResolvedGraph) -> dict[str, int]:
    entities = [entity.model_dump() for entity in graph.entities]
    relationships = []
    for relationship in graph.relationships:
        row = relationship.model_dump(exclude={"evidence"})
        row["evidence"] = [
            {
                "evidence_id": generate_id(
                    "evidence",
                    relationship.relationship_id,
                    item.chunk_id,
                    item.evidence,
                ),
                "chunk_id": item.chunk_id,
                "document_id": item.document_id,
                "quote": item.evidence,
                "confidence": item.confidence,
            }
            for item in relationship.evidence
        ]
        relationships.append(row)

    entity_result = tx.run(WRITE_ENTITIES, entities=entities)
    entities_processed = entity_result.single(strict=True)["processed"]
    nodes_created = entity_result.consume().counters.nodes_created
    if entities_processed != len(entities):
        raise ValueError(f"Expected {len(entities)} entity matches, got {entities_processed}.")

    relationship_result = tx.run(WRITE_RELATIONSHIPS, relationships=relationships)
    relationships_processed = relationship_result.single(strict=True)["processed"]
    counters = relationship_result.consume().counters
    if relationships_processed != len(relationships):
        raise ValueError(
            f"Expected {len(relationships)} relationship matches, "
            f"got {relationships_processed}. Check the endpoint IDs."
        )

    return {
        "Entities processed": entities_processed,
        "Nodes created": nodes_created,
        "Relationships processed": relationships_processed,
        "Relationships created": counters.relationships_created,
        "Evidence nodes created": counters.nodes_created,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a resolved graph into local Neo4j.")
    parser.add_argument("--input", type=Path, default=DEFAULT_GRAPH, help="Resolved graph JSON")
    args = parser.parse_args()
    graph = ResolvedGraph.model_validate_json(args.input.read_text(encoding="utf-8"))

    password = os.getenv("NEO4J_PASSWORD") or dotenv_values(PROJECT_ROOT / ".env").get("NEO4J_PASSWORD")
    if not password:
        raise SystemExit("Set NEO4J_PASSWORD in the project .env file or your environment.")

    with GraphDatabase.driver("bolt://127.0.0.1:7687", auth=("neo4j", password)) as driver:
        with driver.session(database="neo4j") as session:
            counts = session.execute_write(write_graph, graph)

    for label, count in counts.items():
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()

"""
uv run python -m src.graph_insertion.graph_insertion --input data/resolved/corpus.json
"""