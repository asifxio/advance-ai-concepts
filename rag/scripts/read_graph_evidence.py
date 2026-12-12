from dotenv import dotenv_values
from neo4j import GraphDatabase, RoutingControl

password = dotenv_values(".env")["NEO4J_PASSWORD"]

query = """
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

entity_name = input("Entity name: ").strip()

with GraphDatabase.driver(
    "bolt://127.0.0.1:7687", auth=("neo4j", password)
) as driver:
    records, _, _ = driver.execute_query(
        query,
        entity_name=entity_name,
        database_="neo4j",
        routing_=RoutingControl.READ,
    )

if not records:
    print("No supporting evidence found.")

for record in records:
    print(f"{record['source']} → {record['relationship']} → {record['target']}")
    print(f"Quote: {record['quote']}")
    print(f"Source chunk: {record['chunk_id']}")

print(
    f"Answer: {record['source']} provides {record['target']} "
    f"[{record['chunk_id']}]"
)