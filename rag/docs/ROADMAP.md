# Roadmap

## Phase 1 completion target - 2026-12-12

Learner wants to finish Phase 1 today through the build-along. Verified 84 saved chunks across three documents and two saved extraction records from one document. Read-only Neo4j query found four Entity nodes and one Evidence node. EXPLAIN verified support for parameterized relationship types. Current importer selects only the first edge and hardcodes PROVIDES. Next learner exercise: import every resolved edge with its declared type and verify replay. Remaining Phase 1 gates include multi-document resolution and persistence, extraction retry/cache/cost checks, and end-to-end acceptance. No source changes or live extraction in this checkpoint.

## Recovered implementation position — 2026-12-10

This supersedes historical all-unknown status below. Lesson position remains Lesson 6; phases do not map to lesson numbers.

- Phase 1 has real ingestion, constrained extraction, deterministic resolution and disk artifacts, with four narrow passing tests. It is **in progress**, not complete: no Neo4j writer found; corpus-wide resolution, namespace correctness, validation retry/cache/budget and broader acceptance checks remain open.
- Phases 2–5 have no implementation found in inspected source (some dependencies already installed). No retrieval measurements or benchmark exists in inspected files.
- Near-term proposed sequence: recover exact Lesson 6 stopping point; explain current ResolvedGraph and evidence; discuss corpus-wide identity/persistence contract; only then agree small implementation and meaningful persistence validation. Do not implement from this roadmap without explicit source-edit authorization.
- Preserve todos priorities and deferred advanced resolution work. Open ontology-industry question belongs to learning discussion, not an automatic scope expansion. Full recovery evidence: MIGRATION_AUDIT.md.

## Immediate continuation
Learning: Lesson 6 — Neo4j and Graph Persistence; recover exact stopping point and agree next lesson only after checking prior context. Implementation: inspect actual repository, identify last real task and blockers. These are recovery tasks, not a new Phase 0 that resets prior progress.

## Original project phases (all implementation progress unknown until inspection)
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
