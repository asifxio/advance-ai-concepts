# Current status

## Phase 1 completion target - 2026-12-12

Learner wants to finish Phase 1 today through the build-along. Verified 84 saved chunks across three documents and two saved extraction records from one document. Read-only Neo4j query found four Entity nodes and one Evidence node. EXPLAIN verified support for parameterized relationship types. Current importer selects only the first edge and hardcodes PROVIDES. Next learner exercise: import every resolved edge with its declared type and verify replay. Remaining Phase 1 gates include multi-document resolution and persistence, extraction retry/cache/cost checks, and end-to-end acceptance. No source changes or live extraction in this checkpoint.

## Lesson 6 Python graph retrieval verified by learner - 2026-12-12

Learner ran uv run python -m scripts.read_graph_evidence with Pydantic and posted the PROVIDES validation fact, a supporting quote, and chunk_13b0edab28c506932b42. This verifies the sample Python retrieval path for one known entity. Next exercise: render a deterministic cited answer and verify the existing empty-result path with an unknown entity before introducing LLM generation. No source edits in this turn.

## Lesson 6 script organization - 2026-12-12

Sample graph importer is at scripts/import_sample_graph.py. Its module path, imports and syntax were verified after the move. Python graph retriever remains the next learner exercise.

## Lesson 6 Python retrieval checkpoint - 2026-12-12

Learner confirmed seeing validation from the Neo4j Browser query. Quote and chunk values and write replay counts were not pasted. Next build-along exercise: run the same graph traversal from a separate Python script with a parameterized source name and inspect the fact, quote and chunk ID before using the result as LLM context. Python retrieval execution pending.

## Lesson 6 evidence build-along - 2026-12-12

Learner requested continuation after relationship exercise. Prior edge exercise output not supplied. Show how to map the saved evidence into parameters, derive evidence ID with existing generate_id, and merge evidence nodes with the same Cypher statement as the edge. Expected first/replay counts explained. Learner execution pending. Next practice: read the saved edge and its source quote as the first graph retrieval result.

## Lesson 6 relationship build-along - 2026-12-12

Learner requested continuation after the entity batch exercise. Batch terminal results were not supplied. Teach writing the saved PROVIDES edge with matched endpoints and a parameterized stable relationship ID, followed by replay. Sample only. Exercise output pending. Next attach provenance within the same transaction.

## Lesson 6 learner build-along - 2026-12-12

Learner posted a successful first Pydantic write (one node created) and confirmed the expected replay result; second terminal output was not supplied. Next learner task: replace the single-entity write with a parameterized UNWIND query over all four saved entities. Verify processed count and replay creation count, then build relationship writes. Batch exercise execution pending.

## Build-along checkpoint - 2026-12-12

Learner clarified that the goal is to learn by building the GraphRAG project together. Each implementation step should explain the purpose, provide a concrete task the learner can run, and review their code and output. Lesson 6 resumes with a learner-run Python script that loads the existing ResolvedGraph JSON and writes one real entity using parameterized Cypher. Learner execution pending. The earlier rollback exercise was mentor-run only.

## Lesson 6 live Neo4j exercise - 2026-12-12

Supersedes earlier connectivity uncertainty: Neo4j Bolt authentication verified. Rollback-only teaching exercise passed inside one transaction. Committed replay across runs, uniqueness constraints, and production writer remain unverified.

## Neo4j exercise preflight - 2026-12-12

Ran docker compose ps -a neo4j. The Docker Desktop Linux engine pipe returned access denied. TCP port 7687 accepted a connection. Neo4j authentication was not verified. Container state remains unknown. No database write or persistence test was performed. Resume by establishing access to the local Neo4j instance, then run the sample import and replay exercise.

## Lesson 6 evidence design - 2026-12-12

Evidence persistence and transaction boundaries studied as design. Neo4j integration remains pending. No source changes, database calls or tests in this turn.

## Learning/setup observation - 2026-12-12

Introduced parameterized node/relationship write templates, identity-only MERGE, mutable-property SET, uniqueness constraints and MATCH endpoints. Not executed; schema is illustrative, not adopted. docker-compose.yml inspected: configured neo4j:5.26-community with localhost ports 7474/7687, named volumes and environment-sourced authentication. Runtime/connection/database contents unverified. No source/config changes or tests/DB calls. Next learning step: evidence persistence design and transaction boundary before implementation. Earlier source/test inventory remains dated as recorded below.


## Learning clarification - 2026-12-12

Learner needed explanation of why chunk_id is excluded from relationship identity. Two-chunk example introduced: same source/type/target means one aggregated fact with multiple evidence items; chunk-scoped identity would split it. Understanding developing. Next: database match-or-create semantics using stable IDs. Implementation and prior test evidence unchanged; no source changes, tests or DB calls this turn.


## Learning update - 2026-12-12

Lesson 6 remains in progress. Learner correctly explained one relationship with aggregated new evidence. Mentor clarified exact replay adds no duplicate evidence and traced relationship identity/evidence deduplication in EntityResolver.process_record. Pending prediction: why exclude chunk ID/quotation from relationship identity? Next: review answer, then database write semantics. No source edits, tests or DB calls this turn; implementation/test snapshot below remains historical (2026-12-10). Untracked docker-compose.yml observed but not inspected; do not infer database status from it.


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
