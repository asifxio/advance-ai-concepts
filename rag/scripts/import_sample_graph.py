from pathlib import Path
from dotenv import dotenv_values
from neo4j import GraphDatabase

from src.extraction.models import ResolvedGraph
from src.extraction.normalizer import generate_id

path = Path("data/resolved/doc_7a3038a8184f6c10.json")
graph = ResolvedGraph.model_validate_json(path.read_text(encoding="utf-8"))

rows = [
    {"entity_id": entity.entity_id, "name": entity.name}
    for entity in graph.entities
]

password = dotenv_values(".env")["NEO4J_PASSWORD"]

query = """
UNWIND $rows AS row
MERGE (e:Entity {entity_id: row.entity_id})
SET e.name = row.name
RETURN count(e) AS processed
"""

with GraphDatabase.driver(
    "bolt://127.0.0.1:7687", auth=("neo4j", password)
) as driver:
    records, summary, _ = driver.execute_query(
        query,
        rows=rows,
        database_="neo4j",
    )
    print("Entities processed:", records[0]["processed"])
    print("Nodes created:", summary.counters.nodes_created)

    relationship = graph.relationships[0]
    evidence_rows = [
        {
            "evidence_id": generate_id(
                "evidence", relationship.relationship_id, item.chunk_id, item.evidence
            ),
            "chunk_id": item.chunk_id,
            "document_id": item.document_id,
            "quote": item.evidence,
            "confidence": item.confidence,
        }
        for item in relationship.evidence
    ]

    relationship_query = """
    MATCH (source:Entity {entity_id: $source_id})
    MATCH (target:Entity {entity_id: $target_id})
    MERGE (source)-[r:PROVIDES {relationship_id: $relationship_id}]->(target)
    FOREACH (item IN $evidence_rows |
    MERGE (ev:Evidence {evidence_id: item.evidence_id})
    ON CREATE SET ev.relationship_id = r.relationship_id,
                  ev.chunk_id = item.chunk_id,
                  ev.document_id = item.document_id,
                  ev.quote = item.quote,
                  ev.confidence = item.confidence
)
    RETURN count(r) AS processed
    """

    records, summary, _ = driver.execute_query(
        relationship_query,
        source_id=relationship.source_entity_id,
        target_id=relationship.target_entity_id,
        relationship_id=relationship.relationship_id,
        evidence_rows=evidence_rows,
        database_="neo4j",
    )

    print("Relationships processed:", records[0]["processed"])
    print("Relationships created:", summary.counters.relationships_created)
    print("Evidence nodes created:", summary.counters.nodes_created)