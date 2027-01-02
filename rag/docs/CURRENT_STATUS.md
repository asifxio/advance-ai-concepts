# Current status

## Phase 3 vector path — 2026-12-31

Task 3 is complete and uncommitted for review. The question-to-passage entry point passed six focused cases in the 36-test suite, and local HNSW and exact search matched with an injected saved vector. The learner verified the live Google embedding check. HNSW matched exact top-five order and retrieved both labels.

## Phase 3 design checkpoint — 2026-12-31

Phase 3 Tasks 1 and 2 are complete. The [routing seed](../evaluation/routing_seed.json) contains three learner-labeled calibration questions and 11 held-out questions. [`rag.routing`](../src/rag/routing.py) validates route decisions and records the reason when it selects hybrid. All 26 focused routing tests passed offline. The current graph reader supports name-based `PROVIDES` lookups, and the saved corpus contains no edges of that type. Question-to-passage retrieval is next in the [task checklist](../tasks/todo.md). Retrieval dispatch and live evaluation are pending. The Phase 2 implementation checkpoint follows.

## Current implementation and learning checkpoint - 2026-12-26

| Area | Status | Evidence |
|---|---|---|
| Corpus and extraction | Verified for this run | Three documents, 84 chunks processed, 83 valid, one excluded for a quote that failed validation |
| Resolution and graph import | Core Phase 1 verified | 80 entities, 37 typed relationships, 53 evidence records. The learner's replay created zero new entities, edges, or evidence nodes |
| Source traceability | Verified | Read-only checks matched corpus IDs and typed endpoints in Neo4j and all 53 stored quotes to the source chunks under whitespace normalization |
| Vector setup | Extension activation and type check verified by learner | Learner reported `CREATE EXTENSION IF NOT EXISTS vector`, a successful `[1,2,3]` cast to `vector(3)`, and `rag, vector, 1.0.0` from `pg_extension` |
| Vector experiment | Two passage PostgreSQL ranking verified by learner | Both queries ranked the expected passage first. Pydantic distances were 0.2835 and 0.4749. FastAPI distances were 0.2134 and 0.4525. Corpus ingestion and retrieval evaluation remain pending |
| Application layout | Ready for Phase 3 | Shared corpus, vector storage, and retrieval code is under `src/rag/`. Exact and HNSW benchmarks and labels are under `evaluation/` |
| Application HNSW retrieval | Verified live | The reusable top-k query used the existing cosine index and returned three ordered hits with passage text and provenance. The router has yet to call it |
| Later RAG stages | Planned | Routing, answer generation, citation validation, API endpoint, and hybrid-vs-vector evaluation remain future work |
| Corpus loader | Live corpus load verified by learner | Preview found two reusable rows and 82 missing. Apply inserted 82 and confirmed all 84 corpus chunks have `gemini-embedding-001` embeddings |
| Exact retrieval baseline | Live seed scores reported by learner | Six questions over 84 chunks. Mean label Recall@1 = 0.833, @3 = 0.917, @5 = 1.000. Per-question rankings were not supplied |
| Phase 2 exit | Closed with learner sign-off | Verified all 84 source passages and entity lists against PostgreSQL and all 53 saved graph evidence references against stored chunk IDs |
| HNSW comparison | Verified live on the seed set | At ef_search 10, 20, and 40, HNSW reproduced every exact top-five ranking. Mean Recall@1/@3/@5 was 0.833/0.917/1.000. Median warm local SQL latency was 1.631 ms exact and 1.452/1.304/1.266 ms for the three HNSW settings. Each median used 30 SQL round trips |

Learning continuity: Lesson 6 remains the last confirmed numbered lesson; subsequent Phase 2 learning is recorded without inventing a Lesson 7. The learner completed the pgvector activation/type check and selected storing chunk text with vectors. Understanding of the schema trade-offs remains to be assessed. See [HANDOFF.md](HANDOFF.md) for the exact next step. Earlier dated checkpoints below are historical.

Phase 1's graph import and provenance acceptance remain verified as recorded below. The current graph writer is `src/graph_insertion/graph_insertion.py`; the exact code layout is summarized in [ARCHITECTURE.md](ARCHITECTURE.md). The approved table can hold content and embeddings together. The learner reported one stored chunk with 1708 characters, five entity IDs, and a 768-dimensional embedding. Deferred graph work includes embedding-based entity matching and namespace refinement.

## Phase 1 core acceptance - 2026-12-13

Learner posted the corpus import and replay: replay processed 80 entities and 37 relationships and created zero entities, relationships or evidence. Mentor read-only checks matched all 80 corpus entity IDs, 37 typed relationships and endpoints, and 53 evidence records in Neo4j, and verified every stored quote against the original identified chunk using validator whitespace rules. Core Phase 1 deliverable verified with deterministic resolution. One invalid extraction was excluded; embedding-based matching and namespace refinement remain deferred. Phase 2 starts with embedding the original chunks while preserving their IDs.

## Phase 1 corpus resolution - 2026-12-13

Verified matching chunk coverage across all three extraction files and resolved the valid records into data/resolved/corpus.json. Output contains 80 entities, 37 relationships and 53 evidence items. Next: import into Neo4j, replay, and check provenance. No model calls or database writes.

## Phase 1 first full document extracted - 2026-12-13

Learner posted live batched run for doc_7a3038a8184f6c10: 57 processed, 56 valid, one invalid, zero failed or unprocessed. Saved JSONL confirms the invalid chunk was rejected for an unsupported model_dump_json quote. Other two documents each have one valid sample record. Next: finish their extraction, then resolve only valid records and report the exclusion. No agent model calls or database writes.

## Phase 1 batched extraction - 2026-12-12

User reported Gemini free-tier 429 after the one-request-per-chunk runner hit 15 requests per minute. Batching now defaults to six chunks, with 17 cache entries found and an estimated 12 first-pass requests for remaining corpus chunks. Live batched execution pending.

## Phase 1 extraction cost sample - 2026-12-12

Learner supplied one valid extraction from the third document and callback usage of 1,718 input and 328 output tokens on Gemini 3.5 Flash-Lite. Google Gemini Developer API Standard paid prices verified at $0.30 input and $2.50 output per 1M tokens (https://ai.google.dev/gemini-api/docs/pricing). Read-only cache audit: 2 matching entries for 84 chunks. One-sample projection for remaining calls is USD 0.1095, before variation and retries. Next: learner runs full extraction and checks counters before combined resolution and Neo4j replay. No agent model calls.

## Phase 1 live cache and cross-document checkpoint - 2026-12-12

Learner confirmed the repeated one-chunk extraction for a second document was a cache hit with no model call. Offline resolution of the saved extraction inputs to a temporary output yielded 5 entities, 1 relationships, and 1 evidence items. Next: capture input/output token usage on a representative small sample and estimate full extraction cost before bulk ingestion. No additional model calls or Neo4j writes performed in this check.

## Phase 1 multi-file resolution - 2026-12-12

Multi-input resolution is implemented. Single-file output matches the existing saved graph. Replaying a duplicate copy as another input produced 4 entities, 1 relationship, and 1 evidence item across 4 input records. Distinct real documents still need extraction before corpus acceptance.

## Phase 1 extraction cache verified offline - 2026-12-12

Learner implemented and wired extract_with_cache and stated understanding. Temporary-directory fake-extractor checks verified a cache hit on replay, fresh extraction for changed document hash or model, and no caching of invalid results. No paid calls made. Next Phase 1 exercise: run corpus-wide resolution on saved extraction JSONL files with one shared EntityResolver while preparing a representative cost sample before full extraction.

## Phase 1 validation retry verified offline - 2026-12-12

Learner added extract_with_validation_retry and wired it into the runner. Mock checks passed for valid, invalid-then-valid, and invalid-twice paths and verified call counts. The retry repeats the same prompt; feedback is a proposed improvement. Next learner task: reuse valid chunk results using a versioned cache key that reflects the document and extraction inputs. No paid calls made.

## Phase 1 extraction retry exercise - 2026-12-12

Reviewed extract_chunk and run_extraction. The current runner labels a validation failure invalid after the first result and reports exceptions separately. Teaching exercise: retry an invalid result once and keep the last validation result for inspection, preserving current exception handling. Explicitly excludes provider backoff and cache for this step. Next verify with a fake extractor, then add document-hash caching and estimate live run cost. No source changes or paid extraction.

## Phase 1 graph importer - 2026-12-12

General ResolvedGraph JSON importer verified for the saved sample and two relationship types in a rollback-only exercise. Full corpus extraction, shared resolution and Phase 1 acceptance remain open.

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


## Historical inspected checkpoint — 2026-12-10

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

## Historical learning position at migration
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

## Historical implementation action at migration
Read-only repository inspection; record actual files, symbols, stack, Git status and existing tests/results. Distinguish code present from behavior tested and verified. Identify exact unfinished task and blockers before planning changes. Do not run costly or destructive operations without approval.

## Update rule
After meaningful implementation changes, tests or blockers, update this table with status, file/symbol, observed result/date, remaining work and precise next action; append supporting history to IMPLEMENTATION_LOG.md. Sync learning pointer after each lesson. Use DOCUMENTATION_PROTOCOL.md statuses.
