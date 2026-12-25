# Enterprise Knowledge Graph RAG — Learning & Engineering Workspace

## Current project checkpoint · 2026-12-17

Phase 1's core deliverable is recorded as verified: three documents, 84 chunks, 83 valid extraction records, and a queryable Neo4j graph with 80 entities, 37 relationships, and 53 source quotes. Phase 2 has a recorded PostgreSQL connection and one-passage embedding exercise. pgvector is available but was not yet activated in database `rag` at the last query; schema, corpus ingestion, retrieval, and evaluation remain pending.

Start with [HANDOFF.md](HANDOFF.md) for the next build step, [CURRENT_STATUS.md](CURRENT_STATUS.md) for evidence and limits, and [ARCHITECTURE.md](ARCHITECTURE.md) for the current source map. Earlier migration findings remain below as history.

## Historical repository recovery — 2026-12-10

This checkpoint preceded later graph writer and database work. The then-current claim that Neo4j persistence was absent has since been superseded. See CURRENT_STATUS.md and HANDOFF.md for current facts; ARCHITECTURE.md maps current source separately from target. Historical rationale and lesson transcripts remain unrecovered.

Use DOCUMENTATION_PROTOCOL.md status definitions: **implemented** means inspected code, **tested** means actual execution, and **verified** means acceptance criteria met. The older sentence below requiring verified behavior for the word implemented is superseded by this distinction.

> **Purpose:** Learn the theory, engineering principles, implementation details, trade-offs, and evaluation methods behind a hybrid Vector RAG + Knowledge Graph RAG system. Build it deliberately and understand every meaningful decision.

## Start here

1. Read [`PROJECT_OVERVIEW.md`](PROJECT_OVERVIEW.md).
2. Read [`LEARNING_FIRST_AGREEMENT.md`](LEARNING_FIRST_AGREEMENT.md) before helping with implementation.
3. Read [`CURRENT_STATUS.md`](CURRENT_STATUS.md) to understand what is and is not verified.
4. Read [`ARCHITECTURE.md`](ARCHITECTURE.md) for the intended system design.
5. Read [`LEARNING_PATH.md`](LEARNING_PATH.md) for the theory-to-practice sequence.
6. Read [`ROADMAP.md`](ROADMAP.md) for planned milestones.
7. Read [`DECISIONS.md`](DECISIONS.md) and [`LEARNING_LOG.md`](LEARNING_LOG.md) as they grow.

## Source of truth and evidence rules

- The actual source code, tests, configuration, Git history, and observed runtime behavior are authoritative for implementation status.
- These Markdown files capture project intent, learning, decisions, and handovers. They do not prove that a feature exists.
- A feature is **implemented** when the relevant code has been inspected. Mark it **verified** after it meets its acceptance criteria.
- A feature is **tested** only when a test or reproducible validation has actually been run and its result recorded.
- Distinguish clearly between `planned`, `in progress`, `implemented`, `tested`, and `verified`.
- If documentation conflicts with the code, investigate and correct the documentation; do not assume the documentation is right.

## Historical migration evidence boundary

The statements in this section describe what the migration package had recovered at that time; they are not the current implementation inventory. The later repository recovery and Phase 1/Phase 2 evidence above supersede the claims that source, tests, and implementation status were unavailable.

The migration material supplied so far contains:
- A project brief describing a five-phase hybrid GraphRAG project.
- A discussion defining a learning-first ChatGPT Work workflow.
- An explicit preference for understanding the theory, technical details, reasons, and implementation mechanics rather than relying on vibe coding.

It does **not** contain source code, test output, Git history, or a feature-by-feature implementation report. Therefore, implementation status and prior mastery are currently unverified. See [`CURRENT_STATUS.md`](CURRENT_STATUS.md).

## Project outcome

A FastAPI service that answers questions using a hybrid retrieval system:
- A graph store (the supplied brief proposes Neo4j) for entity relationships and multi-hop traversal.
- A vector store (the supplied brief proposes PostgreSQL with pgvector) for semantic passage retrieval.
- Shared chunk identifiers to connect graph evidence and source passages.
- A controlled query router.
- Grounded answer generation with validated citations.
- An evaluation comparing the hybrid system against a vector-only baseline across question complexity.

The corpus and current implementation choices are documented in the repository. Remaining design choices include the production vector schema/index, retrieval approach, routing, answer/citation contract, deployment, and evaluation methodology. Keep these target requirements separate from implemented behavior.

## Suggested repository structure

```text
project-root/
├── README.md
├── AGENTS.md
├── docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── ARCHITECTURE.md
│   ├── CURRENT_STATUS.md
│   ├── DECISIONS.md
│   ├── LEARNING_LOG.md
│   ├── LEARNING_PATH.md
│   ├── ROADMAP.md
│   ├── IMPLEMENTATION_LOG.md
│   ├── GLOSSARY.md
│   └── HANDOFF.md
├── src/
├── tests/
├── data/                 # Keep private/copyrighted data and secrets out of Git
└── ...
```

This is a proposed documentation layout, not a claim about the existing repository.
