# Enterprise Knowledge Graph RAG — migration guide

## Current project checkpoint · 2026-12-17

The core Phase 1 graph pipeline is verified on three documents. Extraction processed **84 chunks** and accepted **83 records**. The resulting Neo4j corpus contains **80 entities, 37 typed relationships, and 53 supporting quotes**. Importing the same corpus again created zero new graph records.

Phase 2 is in progress. PostgreSQL connectivity to `rag` succeeded and pgvector 1.0.0 is available, but the latest recorded query showed it was not activated in the database. A single-passage embedding and similarity exercise has been reported; vector schema, corpus ingestion, retrieval, and evaluation are still pending.

**Next:** review the learner's pending DBeaver output for extension activation and a `vector(3)` cast. Preserve original chunk IDs when defining the vector row contract. See the [handoff](docs/HANDOFF.md), [current status](docs/CURRENT_STATUS.md), and [roadmap](docs/ROADMAP.md).

The migration notes below are historical.

## Repository inspection checkpoint — 2026-12-10

Existing project recovered: ingestion, structured extraction, deterministic per-file entity resolution and JSON graph output. Three saved documents / 84 chunks; sample extraction: 2 valid records -> 4 entities / 1 relationship. Existing tests: **4 passed**, with 18 dependency warnings. No Neo4j/vector/router/answer/API integration found in inspected source; installed dependencies alone do not establish implementation.

Latest studied lesson remains **Lesson 6 — Neo4j and Graph Persistence**. Exact subtopic and mastery remain unrecovered; no curriculum reset or automatic advancement. See [current handoff](docs/HANDOFF.md), [implementation status](docs/CURRENT_STATUS.md) and [recovery audit](docs/MIGRATION_AUDIT.md). Historical migration statements below describe the earlier evidence boundary.

**Migration checkpoint: 2026-12-09.** This is a documentation overlay, not a replacement for the project's existing code or README. Merge into your existing repository without overwriting existing project documentation blindly.

## Historical migration handoff
- Last lesson studied: **Lesson 6 — Neo4j and Graph Persistence** (explicitly confirmed by learner). Exact stopping point within the lesson and completion/mastery are unknown.
- Actual implementation checkpoint: not recovered; repository, tests and Git history were not available during migration. Unknown does not mean not started.
- Original custom instructions: unavailable; `AGENTS.md` and `docs/LEARNING_FIRST_AGREEMENT.md` reconstruct the known preferences, not the original text.
- Start with [HANDOFF](docs/HANDOFF.md), [LEARNING_LOG](docs/LEARNING_LOG.md), [CURRENT_STATUS](docs/CURRENT_STATUS.md) and [MIGRATION_AUDIT](docs/MIGRATION_AUDIT.md).

## Documentation map
| File | Responsibility |
|---|---|
| AGENTS.md | Mandatory assistant behavior and update triggers |
| docs/DOCUMENTATION_PROTOCOL.md | Detailed maintenance and evidence rules |
| docs/PROJECT_OVERVIEW.md | Scope and original requirements |
| docs/ARCHITECTURE.md | Target vs actual architecture |
| docs/CURRENT_STATUS.md | Current implementation and learning pointers |
| docs/LEARNING_LOG.md | Actual lesson history and precise resume point |
| docs/LEARNING_PATH.md | Original lesson sequence recovery and reference curriculum |
| docs/LEARNING_FIRST_AGREEMENT.md | Teaching and collaboration method |
| docs/DECISIONS.md | Requirements, proposals and accepted decisions |
| docs/ROADMAP.md | Outstanding work and milestones |
| docs/IMPLEMENTATION_LOG.md | Actual implementation events and validation |
| docs/GLOSSARY.md | Technical reference, not evidence of mastery |
| docs/HANDOFF.md | Start/end session continuity |
| docs/MIGRATION_AUDIT.md | Missing evidence and recovery checklist |
| docs/sources/ORIGINAL_PROJECT_BRIEF.txt | Verbatim supplied project brief |

Source code, configuration, tests and runtime evidence establish implementation. The learner's own statements and lesson transcripts establish learning progress. Neither can substitute for the other. See DOCUMENTATION_PROTOCOL.md.

The eventual portfolio README must open with a real benchmark table (vector-only vs hybrid by hop count) above its architecture diagram. Do not invent benchmark results or replace an existing README with this migration guide.
