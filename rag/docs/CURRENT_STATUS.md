# Current status

## Current inspected checkpoint — 2026-12-10

Supersedes historical implementation unknowns below. Evidence, exact commands and limitations: [MIGRATION_AUDIT.md](MIGRATION_AUDIT.md), repository recovery section.

Learning remains **Lesson 6 — Neo4j and Graph Persistence**, reconfirmed by learner; completion, mastery and exact subtopic unassessed. No lesson advanced in this session.

| Component | Current status | Evidence / remaining work |
|---|---|---|
| Corpus / ingestion / chunk IDs | Implemented; narrow tests passed | src/ingestion/*.py; 3 documents, 84 saved chunks; HTTP fetching not rerun |
| Ontology / extraction | Implemented; saved sample revalidated | 8 entity types, 11 schema relations; prompt lists 10; LangChain/Pydantic; 2 valid saved records; no fresh LLM call |
| Entity resolution | Implemented; narrow tests and sample replay passed | EntityResolver; one input file per run; 4 saved entities / 1 edge; namespace and corpus integration gaps |
| Neo4j persistence | Dependency installed; source not found | No driver use, writer, Cypher or constraints in inspected source; external database state unknown |
| Embeddings / pgvector / HNSW | Dependencies installed; source not found | No vector pipeline, schema or metrics |
| Router / graph templates | Source not found | Target only |
| Fusion / answers / citations | Source not found | Target only |
| FastAPI endpoint | Dependency installed; route not found | rag.main only prints greeting |
| Evaluation / baseline | Source/results not found | No benchmark claimed |

**Validation:** project venv Python 3.14.7; pytest: 4 passed, 18 warnings (2026-12-10). Saved extraction quotation/reference checks pass and resolution reproduces saved JSON. No end-to-end or database acceptance verified.

**Open work:** corpus-wide resolution; namespace ownership (saved dataclasses incorrectly scoped to pydantic); schema/prompt BELONGS_TO mismatch; missing validation retry/cache/budget; graph writer/design and later retrieval phases. Preserve existing dirty Git tree. Current provider configuration is google_genai / gemini-3.5-flash-lite; historical choice rationale unknown.

**Next action (updated 2026-12-10):** learner requested mentor-led continuation from files and last chat. Resume Lesson 6 with the saved Pydantic PROVIDES validation edge: distinguish identity resolution, persistence and provenance; assess repeated-fact/additional-evidence prediction, then discuss repeatable writes and corpus-wide integration. Historical exact subtopic remains unknown; do not ask learner to reconstruct history again. No source changes authorized. Documentation maintenance follows AGENTS.md / DOCUMENTATION_PROTOCOL.md automatically.

**As of migration: 2026-12-09.** No repository inspection or project test execution was available. All implementation unknowns below are evidence gaps, not claims that work is absent.

## Learning position
Latest confirmed lesson: **Lesson 6 — Neo4j and Graph Persistence**. See LEARNING_LOG.md for canonical history and resume point. Detailed lesson record is not recovered. Do not infer implementation completion from learning.

## Implementation inventory to recover
| Component | Status | Evidence needed |
|---|---|---|
| Repository, language, dependency versions, environment | Unknown | Tree, manifests, config examples, Git |
| Corpus selection, parsing, chunking, chunk IDs | Unknown | Data description, source and sample chunks |
| Ontology and structured extraction | Unknown | Schema, prompts, validators, retry/cache code |
| Entity resolution | Unknown | Matching rules, canonical IDs, aliases, evaluation |
| Neo4j graph persistence | Unknown | Graph writer, constraints, MERGE queries, ingestion tests |
| Embeddings, pgvector, HNSW | Unknown | Models, SQL schema/index, retrieval metrics |
| Query router and graph templates | Unknown | Routing code, query library, logs |
| Evidence merge, answer generation, citations | Unknown | Pipeline and validation tests |
| FastAPI endpoint | Unknown | Routes, contracts, integration tests |
| Evaluation and benchmark | Unknown | Dataset, baseline, runs, metrics |

## Confirmed project intent
Hybrid graph + vector retrieval, shared chunk IDs, provenance, entity resolution, safe graph queries, citation validation and vector baseline evaluation. See original brief and PROJECT_OVERVIEW.md.

## Next implementation action
Read-only repository inspection; record actual files, symbols, stack, Git status and existing tests/results. Distinguish code present from behavior tested and verified. Identify exact unfinished task and blockers before planning changes. Do not run costly or destructive operations without approval.

## Update rule
After meaningful implementation changes, tests or blockers, update this table with status, file/symbol, observed result/date, remaining work and precise next action; append supporting history to IMPLEMENTATION_LOG.md. Sync learning pointer after each lesson. Use DOCUMENTATION_PROTOCOL.md statuses.
