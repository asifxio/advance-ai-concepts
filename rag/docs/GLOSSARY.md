# Glossary — reference only

## Terms introduced in Phase 2 - 2026-12-17

| Term | Project example |
|---|---|
| PostgreSQL extension | Database-installed feature package that adds types and functions. The `vector` extension must be enabled in database `rag` before using its vector type. Availability in PostgreSQL does not mean it is installed in that database. |
| `vector(n)` | pgvector type whose value has `n` numeric components; `vector(3)` is a small type check, while the recorded embedding trial uses 768 dimensions. |

## Terms introduced in Phase 2 - 2026-12-13

| Term | Project example |
|---|---|
| Embedding | An ordered list of numbers produced from a passage or a search question by an embedding model. |
| Vector dimension | The number of values in one embedding. A vector column with a fixed dimension requires that size for each stored embedding. |
| Vector similarity | A score computed from a question vector and a passage vector to rank passages for retrieval. |
| Cosine similarity | The dot product divided by the product of the vector lengths. It compares direction, with higher scores indicating more closely aligned vectors. |
| Shared chunk ID | `chunk_386246ac5358b86f793f` identifies both the source of a graph quote and its intended vector record. |

## Terms practiced in Phase 1 - 2026-12-13

| Term | Project example |
|---|---|
| Batched extraction | A single model request contains several chunks. Each returned record is checked against its own source chunk. |
| Cache hit | A valid extraction for the same document, chunk, and model configuration is loaded from disk without another model call. |
| Shared chunk ID | The stable ID that identifies the original passage in graph evidence. Phase 2 vector records will reuse it. |
| Corpus graph | The combined resolved entities, typed relationships, and supporting evidence from all three documents. |

Definitions below are reference material, not proof these topics were learned. Actual learning evidence belongs in LEARNING_LOG. Lesson 6 practice and learner evidence are recorded in LEARNING_LOG.md.

| Term | Working definition |
|---|---|
| RAG | Retrieve external evidence to condition answer generation |
| Embedding | Learned numerical vector representation |
| Dense retrieval | Search using learned dense vectors |
| Chunk / chunk ID | Indexed text unit / stable cross-store identifier |
| Knowledge graph | Structured entities and relationships |
| Entity / relationship | Represented object / typed connection |
| Ontology | Domain types, relations and semantic constraints |
| Entity resolution | Determine whether mentions refer to the same entity |
| Canonical entity / alias | Selected identity / alternate mention name |
| Provenance | Evidence origin and lineage |
| Multi-hop | Follow multiple relationship or reasoning steps |
| Neo4j | Property graph database |
| Cypher | Declarative graph query language |
| MERGE | Match or create a pattern; uniqueness depends on model and constraints |
| Idempotency | Repeating an operation has the same intended effect |
| pgvector | PostgreSQL vector extension |
| HNSW | Hierarchical Navigable Small World approximate search index |
| ANN | Approximate nearest-neighbor search |
| Recall@k | Fraction of relevant items retrieved in top k under defined relevance set |
| Router | Selects retrieval strategy |
| Evidence fusion | Combines evidence from retrieval paths |
| Citation validation | Verify citation membership; support requires separate assessment |
| Baseline / ablation | Reference comparison / experiment removing a component |

When a concept is studied, refine definition and add lesson reference, example and caveat as appropriate. Mark reference-only vs covered, without implying mastery. Preserve definitions when reorganizing.

## Lesson 6 terminology introduced - 2026-12-12

Idempotency: applying the same input again leaves the intended stored state unchanged. Resolver example: repeating an identical valid record in the same resolver instance adds neither an identical relationship nor duplicate chunk/quotation evidence. A new supporting chunk is new input and may add evidence. Term introduced by mentor; learner application not yet assessed. Database idempotency has not been implemented or verified by this explanation.

## Lesson 6 Cypher terms introduced - 2026-12-12

- CREATE: create the specified new graph elements.
- MATCH: find existing graph patterns; no creation.
- MERGE: reuse an exact matching pattern, otherwise create it. Matching properties determine identity for that operation; database uniqueness constraints provide separate integrity enforcement.
- SET: assign properties independently of the identity pattern.
- Property uniqueness constraint: enforce unique property values within a node label or relationship type; does not itself require the property to exist.

Sources: https://neo4j.com/docs/cypher-manual/5/clauses/merge/ and https://neo4j.com/docs/cypher-manual/5/constraints/create-constraints/ . Terms introduced via illustrative queries; learner application unassessed.

## Lesson 6 evidence terminology - 2026-12-12

Atomic transaction: the grouped writes commit together or roll back together. Example: the fact edge and the supplied evidence for it form one unit of work. Introduced in Lesson 6. Learner application unassessed.

