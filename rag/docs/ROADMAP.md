# Roadmap

## Current checkpoint - 2026-12-17

Phase 1 graph ingestion, replay, and evidence provenance are documented as accepted. Phase 2 is the active milestone. PostgreSQL connectivity to database `rag` succeeded; pgvector 1.0.0 was available but not installed in the database at the last recorded check. A one-passage embedding and two-query cosine comparison have been reported. Persistent vector schema, corpus ingestion, retrieval, and retrieval evaluation remain outstanding.

**Immediate next action:** review the learner's pending `CREATE EXTENSION vector` and `vector(3)` check output. Then agree the table contract using original chunk IDs before implementing persistence. Preserve the existing 768-dimensional sample configuration as a trial; do not treat it as a corpus-wide decision. See [HANDOFF.md](HANDOFF.md) for learning continuity and exact evidence.

## Next milestone - Phase 2

**Phase 1 core deliverable verified on 2026-12-13.** Replay created no duplicates across the corpus. Verified quote provenance connects 53 evidence records to original chunks. Use the existing deterministic resolver for this baseline and track embedding-based matching and namespace refinement separately.

1. Choose an embedding model and verify its vector dimension and similarity metric on a small sample of the original 84 chunks.
2. Store the original chunk ID, the embedding, and available source metadata in PostgreSQL with pgvector.
3. Build a semantic retrieval query. Validate shared IDs, then evaluate HNSW retrieval on a labeled set using Recall@k before adding routing.

The immediate extension/type check above precedes these milestones. Phase 2 implementation and retrieval metrics are pending. Earlier roadmap entries below are historical.

## Phase 1 core acceptance - 2026-12-13

Learner posted the corpus import and replay: replay processed 80 entities and 37 relationships and created zero entities, relationships or evidence. Mentor read-only checks matched all 80 corpus entity IDs, 37 typed relationships and endpoints, and 53 evidence records in Neo4j, and verified every stored quote against the original identified chunk using validator whitespace rules. Core Phase 1 deliverable verified with deterministic resolution. One invalid extraction was excluded; embedding-based matching and namespace refinement remain deferred. Phase 2 starts with embedding the original chunks while preserving their IDs.

## Phase 1 batched extraction - 2026-12-12

Phase 1 corpus extraction now supports batching and quota checkpoint/resume after user reported a Gemini 429. Live corpus extraction and final Neo4j replay remain pending.

## Phase 1 multi-file resolution - 2026-12-12

Shared multi-file resolution is implemented and verified for replay. Phase 1 still requires representative cost estimation, extraction across distinct corpus documents, and end-to-end import checks.

## Phase 1 graph importer - 2026-12-12

Phase 1 persistence now supports an arbitrary resolved graph JSON input. Verified sample replay and two relationship types. Corpus-wide extraction/resolution and Phase 1 acceptance remain pending.

## Phase 1 completion target - 2026-12-12

Learner wants to finish Phase 1 today through the build-along. Verified 84 saved chunks across three documents and two saved extraction records from one document. Read-only Neo4j query found four Entity nodes and one Evidence node. EXPLAIN verified support for parameterized relationship types. Current importer selects only the first edge and hardcodes PROVIDES. Next learner exercise: import every resolved edge with its declared type and verify replay. Remaining Phase 1 gates include multi-document resolution and persistence, extraction retry/cache/cost checks, and end-to-end acceptance. No source changes or live extraction in this checkpoint.

## Recovered implementation position — 2026-12-10

This supersedes historical all-unknown status below. Lesson position remains Lesson 6; phases do not map to lesson numbers.

- Phase 1 has real ingestion, constrained extraction, deterministic resolution and disk artifacts, with four narrow passing tests. It is **in progress**, not complete: no Neo4j writer found; corpus-wide resolution, namespace correctness, validation retry/cache/budget and broader acceptance checks remain open.
- Phases 2–5 have no implementation found in inspected source (some dependencies already installed). No retrieval measurements or benchmark exists in inspected files.
- Near-term proposed sequence: recover exact Lesson 6 stopping point; explain current ResolvedGraph and evidence; discuss corpus-wide identity/persistence contract; only then agree small implementation and meaningful persistence validation. Do not implement from this roadmap without explicit source-edit authorization.
- Preserve todos priorities and deferred advanced resolution work. Open ontology-industry question belongs to learning discussion, not an automatic scope expansion. Full recovery evidence: MIGRATION_AUDIT.md.

## Historical migration continuation
Learning: Lesson 6 — Neo4j and Graph Persistence; recover exact stopping point and agree next lesson only after checking prior context. Implementation: inspect actual repository, identify last real task and blockers. These are recovery tasks, not a new Phase 0 that resets prior progress.

## Original project phases and exit criteria
| Phase | Intended work | Exit evidence |
|---|---|---|
| 1 — graph ingestion | Corpus, ontology, extraction, schema/retry/cache, entity resolution, Neo4j MERGE/provenance | Validated extraction, canonical entities, repeatable writes, source traceability |
| 2 — vector index | Same chunks, embeddings, pgvector metadata, HNSW | Shared IDs tested, labeled Recall@k and latency, tuned ef_search |
| 3 — routing | Few-shot enum, low-confidence both, entity resolution, safe templates, logs | Routes evaluated, independent retrieval tests, no arbitrary Cypher |
| 4 — grounded answers | Verbalized paths, labeled fusion/dedup, claim citations | Retrieved-ID checks, regeneration for invalid citations, support evaluation (additional suggestion) |
| 5 — benchmark | 50–100 stratified questions, vector baseline vs hybrid, accuracy/latency/cost | Reproducible benchmark and README above architecture; FastAPI endpoint |

Stretch: incremental updates, community detection, graph visualization. No claim these are underway or completed.

## Maintenance
After each milestone, blocker or priority change, update current phase, exact next task, dependencies, acceptance criteria and evidence links. Do not reorder or repeat completed milestones without reason. Keep numbered lessons distinct from implementation phases. Sync HANDOFF and CURRENT_STATUS; record design rationale in DECISIONS. Advance based on actual understanding and appropriate validation, not code volume.
