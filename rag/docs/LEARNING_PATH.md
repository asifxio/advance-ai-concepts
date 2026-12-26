# Learning path

## Current learning checkpoint - 2026-12-26

Lesson 6 practical work reached Neo4j import, repeatable writes, source evidence retrieval, and cross-document resolution. Subsequent project learning has covered Phase 2 embeddings, provenance, similarity, and pgvector activation/type checking. The learner has chosen to store chunk content with vectors; table schema and understanding of trade-offs remain to be worked through. See [LEARNING_LOG.md](LEARNING_LOG.md) and [HANDOFF.md](HANDOFF.md). The original next lesson number remains unrecovered; do not infer or assign one.

## Original numbered curriculum — authoritative when recovered
| Lesson | Title | Status |
|---|---|---|
| 1–5 | Not recovered | Do not assign new titles or infer completion |
| 6 | Neo4j and Graph Persistence | Practiced in the verified Phase 1 build |
| 7 onward | Not recovered | Do not invent the next lesson |

Use the verified learning checkpoint above to resume. Preserve the original lesson numbering.

## Reference curriculum (new suggested topic map, NOT lesson numbers)
These are project-relevant topics drawn from the brief and supplementary engineering knowledge. No topic here is marked as studied solely by appearing in this file. Order can be adapted to recovered lessons.

| Area | Theory / practice | Suggested validation |
|---|---|---|
| Engineering foundations | Python typing, validation, async, SQL transactions, APIs, Git, config, tests | Trace a request and persistence operation |
| RAG and IR | Sparse vs dense, embeddings, similarity, chunking, top-k, metadata, reranking | Evaluate small vector experiment |
| Knowledge representation | Property graphs/RDF, ontology, directed relations, paths, cycles, provenance | Design ontology and justify it |
| Extraction | NER, relation extraction, structured schema, confidence, retry/cache/cost | Validate and manually assess extraction |
| Entity resolution | Normalization, fuzzy/embedding matching, canonical IDs, aliases, false merges/splits | Labeled match/non-match evaluation |
| Graph persistence | Neo4j property graph, Cypher MATCH/CREATE/MERGE, constraints, indexes, transactions, idempotency | Repeat ingestion and verify no duplicates |
| Vector persistence | pgvector, exact vs ANN, HNSW, ef_search, recall/latency, versioning | Compare exact and approximate retrieval |
| Routing | Intent, enum, confidence/fallback, query templates, graph/vector/both | Evaluate routes and errors |
| Evidence/grounding | Path verbalization, fusion, provenance, citation membership/support, abstention | Test invalid/unsupported citations |
| Evaluation | Gold evidence, Recall@k/MRR/nDCG, accuracy by hops, latency/cost, baselines, ablations | Reproducible benchmark |
| Production | API contracts, logging, injection, least privilege, timeouts, incremental updates | Threat model and failure tests |

## Maintenance
Record actual numbered lesson sequence only from original transcripts or learner confirmation. Update after agreed curriculum changes; record learned material and outcomes in LEARNING_LOG, not here. Never infer that reference topic position maps to Lesson 6 or Lesson 7.
