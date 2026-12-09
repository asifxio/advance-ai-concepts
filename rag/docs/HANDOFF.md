# Handoff — resume existing project

## Current resume snapshot — 2026-12-10

- Learning: Lesson 6 - Neo4j and Graph Persistence. Historical exact subtopic unknown. Mentor-led resumption uses saved Pydantic PROVIDES validation edge to introduce persistence, identity and provenance; learner prediction pending. Completion/mastery unassessed. Preserve numbering.
- Implementation: HTML ingestion -> 84 chunks across 3 software-doc pages -> structured extraction -> deterministic per-file resolution -> JSON. Saved sample: 2 valid extraction records, 4 entities, 1 relationship. Neo4j/vector/router/answer/API/evaluation integration not found in inspected source; external DB state unknown.
- Validation: venv Python 3.14.7, pytest 4 passed / 18 warnings; saved extraction/source checks pass and graph reproduces in memory. No live model, network ingestion or DB tests. Full evidence: MIGRATION_AUDIT.md, CURRENT_STATUS.md, ARCHITECTURE.md, IMPLEMENTATION_LOG.md.
- Preserve pre-existing dirty changes (resolver/runners/tests/data/docs plus tracked modifications). No source code changed in inspection. Source edits remain subject to explicit approval.
- Open: namespace heuristic incorrectly scopes dataclasses to pydantic; corpus-wide resolver integration; BELONGS_TO prompt/schema mismatch; missing validation retry/cache/cost accounting and broader tests. Historical last task/error and adopted-choice rationale remain unrecovered.
- First action next session: review pending exercise: same Pydantic PROVIDES validation fact in a different chunk, with the same resolved identities; distinguish two entities, one relationship and additional evidence. Then teach repeatable writes, uniqueness and transactions before implementation. Learner asked mentor to determine continuation; do not repeat historical checkpoint question. Do not automatically start Lesson 7.
- Documentation reconciled this session: README.md, docs/README.md, CURRENT_STATUS, ARCHITECTURE, IMPLEMENTATION_LOG, LEARNING_LOG, HANDOFF, MIGRATION_AUDIT, DECISIONS, ROADMAP. No curriculum or collaboration-rule changes needed; existing mandatory maintenance applies automatically. Historical snapshots below retained as history, not current facts.

## Snapshot at migration (2026-12-09)
- Learning: **Lesson 6 — Neo4j and Graph Persistence**, latest studied according to learner. Exact last subtopic/exercise, lesson completion, mastery, Lessons 1–5 titles and Lesson 7 plan not recovered.
- Implementation: actual files, features, tests, last change and blockers not recovered. Do not treat this as a fresh project.
- Decisions: project brief preserved; accepted historical design choices and rationale not recovered.
- Preferences: learning-first, theory/technical mechanisms/all whys and hows, not vibe coding. Source edits only with explicit authorization under reconstructed agreement. Original custom instructions unavailable.

## First Work session
Read AGENTS, DOCUMENTATION_PROTOCOL, LEARNING_LOG, CURRENT_STATUS, DECISIONS, ARCHITECTURE, MIGRATION_AUDIT and original brief. Read existing repository docs and inspect source, manifests, configs without secrets, Git and tests. Do not overwrite or reset existing work. Recover original lesson conversations if provided; reconstruct original sequence and exact stopping point with source references. If absent, ask a focused checkpoint question rather than replaying all lessons. Explain actual stack and implementation with evidence, list discrepancies and remaining unknowns, propose next step based on recovered state. No source modifications in initial inspection.

## End every substantial session
Update this snapshot to include date, latest lesson and exact next subtopic/exercise, latest verified implementation task and files, actual test results, decisions, blockers, pending documentation and first action next session. Synchronize canonical files per DOCUMENTATION_PROTOCOL. Do not replace historical entries; update summary pointers. Report actual writes or pending patches. Later verified checkpoints supersede this migration snapshot.
