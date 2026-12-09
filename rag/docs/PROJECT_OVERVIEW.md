# Project overview

## Purpose
Enterprise Knowledge Graph RAG: learn where embeddings fail on relationship-heavy questions and how explicit graph traversal can complement semantic passage retrieval. The learner's goal is to understand theory, technical mechanisms, why and how, not vibe coding.

## Original requirements (see sources/ORIGINAL_PROJECT_BRIEF.txt)
1. Choose a corpus with genuine relationships (SEC filings, internal wiki, citation-linked papers or product dependencies). Define a constrained ontology (suggested 5–10 entity types, 8–15 relation types). Chunk documents; extract using Claude per brief with strict entity type, canonical name, relationship type, source chunk ID and confidence schema; validate and retry. Resolve aliases by normalization and tuned embedding similarity, store aliases; use MERGE and provenance on edges. Budget extraction cost and cache by document hash.
2. Embed same chunks in PostgreSQL/pgvector with document ID, section path, date and mentioned entity IDs. Share chunk IDs with graph. HNSW, tune ef_search and measure Recall@k before building router.
3. Cheap few-shot enum router; low-confidence fallback runs both. Graph for connection/multi-hop/comparison/aggregation; vectors for definitions/policies/single facts. Resolve question entities and use parameterized Cypher templates, never arbitrary generated Cypher. Log decisions and outcomes.
4. Verbalize graph paths, merge and deduplicate, label graph facts vs passages, require per-claim citations; validate retrieved chunk membership, reject and regenerate invalid citations.
5. Benchmark 50–100 questions across single/two/three hops, aggregation and out-of-scope refusal. Same questions for vector-only and hybrid. Report accuracy by type, latency, query cost and graph ingestion cost. Expected multi-hop gains are a hypothesis, not a result.

## Done when
FastAPI endpoint answers with validated citations; README starts with real benchmark table above architecture. Stretch: incremental graph updates, community detection, graph visualization.

## Risks from brief
Open ontology, unresolved duplicate entities, raw generated Cypher, corpus without relationships.

## Additional engineering considerations (suggestions, not historical decisions)
Identity verification beyond embeddings, uniqueness constraints, claim-to-evidence support beyond citation membership, least-privilege queries, cost/latency measurement and reproducibility. Actual corpus, dependencies, ontology and models are not recovered; inspect repo/decisions before choosing them again.

Update only when scope, requirements or acceptance criteria change; preserve original brief unchanged.
