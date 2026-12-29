"""Read graph evidence using reviewed Cypher templates."""

from neo4j import RoutingControl

PROVIDES_EVIDENCE = """
MATCH (source:Entity {name: $entity_name})-[r:PROVIDES]->(target:Entity)
MATCH (ev:Evidence {relationship_id: r.relationship_id})
RETURN source.name AS source,
       type(r) AS relationship,
       target.name AS target,
       ev.quote AS quote,
       ev.chunk_id AS chunk_id
ORDER BY ev.chunk_id, ev.evidence_id
LIMIT 5
"""


def read_provides_evidence(driver, entity_name):
    records, _, _ = driver.execute_query(
        PROVIDES_EVIDENCE,
        entity_name=entity_name,
        database_="neo4j",
        routing_=RoutingControl.READ,
    )
    return records
