# Decisions

## Phase 3 routing contract — proposed 2026-12-31

Use a few-shot classifier with a validated graph/vector/hybrid enum. Use hybrid for questions needing both evidence types and as the fallback for low-confidence or invalid classifier output. Preserve the reason for choosing hybrid in the routing log. Graph execution resolves mentions to node IDs and uses reviewed parameterized templates. The current reader covers name-based PROVIDES lookups only. Preserve evidence and provenance when grouping results by chunk ID across backends. Evaluate routing on labeled questions and test each retriever independently. A deterministic baseline can expose ambiguous labels before introducing a model. Confidence policy and initial template coverage are open.

The learner approved the [plan](../tasks/plan.md#proposed-design) and confirmed `hybrid` for intentionally mixed evidence. The plan proposes an explicit abstention signal as the initial confidence policy and gives invalid output and classifier failure distinct fallback reasons. This keeps the first evaluation interpretable without assuming a calibrated numeric score. The [fixture](../evaluation/routing_seed.json) records intended route separately from graph outcome so ambiguity and unavailable templates can be scored independently of route choice. The planned graph cases now include a held-out `EXTENDS` path alongside `USES` and `BELONGS_TO`.

Task 2 implements that policy in [`rag.routing`](../src/rag/routing.py). An explicit null graph request preserves a valid route when the question calls for an unavailable graph operation. An invalid graph request invalidates the response and clears the graph input on fallback. A validated graph request can be preserved on abstention. Graph input is limited to a recognized intent, an allowed relationship type, and at most two bounded entity mentions. The configured chat model is supplied by the caller so classifier tests can run offline. Live confidence behavior will be measured on the held-out set.

## Application and evaluation layout

Keep reusable corpus, vector storage, retrieval code, and the corpus loading command in `src/rag/`. Keep benchmarks, metrics, and seed labels in `evaluation/`, and demos in `examples/`. These modules provide the current entry points and supersede the historical `scripts/` layout.

## Phase 2 HNSW setting for the current corpus

Use ef_search 10 as the local evaluation starting point. It was the smallest tested setting and matched every exact top-five result on the six labeled questions. Settings 20 and 40 recovered the same neighbors. The latency measurements are from a single small local run, so repeat the sweep if the corpus or workload changes.

## Phase 2 store chunk text with its embedding - 2026-12-26

**Status: accepted by learner for the Phase 2 project design.** Store the original chunk content alongside its embedding and chunk metadata in PostgreSQL. Rationale: a successful vector search should be able to return the retrieved passage directly, without an additional lookup into the JSONL chunk files. Keep the stable original `chunk_id` so vector results still join to Neo4j evidence and citations.

Alternative considered: store only IDs, metadata, and vectors in PostgreSQL, then fetch text from the original chunk files. This avoids copying text but requires and maintains a second lookup path. The choice to store content is a target design decision only; no table or application code has been created. Table schema, update/version behavior, and corpus embedding ingestion remain to be designed.

## Phase 2 sample embedding configuration - 2026-12-13

Trial configuration: `gemini-embedding-001`, `RETRIEVAL_DOCUMENT`, and 768 dimensions. The text-only model supports explicit passage and query task types and can use the existing Gemini client. Google's default is 3072 dimensions. The trial uses a documented smaller size that fits pgvector's standard HNSW `vector` index limit. Gemini Embedding 2 is an available alternative. Confirm the live output length and evaluate retrieval before adopting a corpus-wide configuration. Distance metric remains open.

References: https://ai.google.dev/gemini-api/docs/embeddings and https://github.com/pgvector/pgvector#hnsw.

Learner verified the requested 768 dimensions on one passage. Cosine similarity is the trial metric for comparing two query vectors against that passage. Corpus-wide retrieval quality and the final storage/index settings remain open.

## Proposed local PostgreSQL setup - 2026-12-13

Use `pgvector/pgvector:1.0.0-pg16` in the existing Compose project for the build-along. It bundles pgvector with PostgreSQL and pins both versions. Use a localhost port and a named volume alongside the existing Neo4j service. A plain PostgreSQL image would require a separate pgvector installation. Compose parsing and PostgreSQL connectivity were later recorded as successful. The database reported pgvector 1.0.0 available but not installed; extension activation and the durable schema remain pending. This records the observed setup, not final adoption of vector schema/index choices.

## Phase 1 baseline and Phase 2 identity contract - 2026-12-13

- **Verified design in use:** Evidence nodes are keyed by relationship ID, chunk ID, and exact quote. The graph import preserves existing IDs and writes the input graph in one transaction. This supports replay and direct lookup of source quotes.
- **Resolution baseline:** Deterministic identity rules produced the verified corpus. The original embedding-based matching proposal and namespace refinement remain deferred. Resolution accuracy has not been measured.
- **Phase 2 requirement:** Reuse the original chunk ID in vector records. The embedding model, dimension, metric, and index configuration remain open.

## Phase 1 batched extraction - 2026-12-12

Use bounded multi-chunk requests, per-chunk citation validation, one grouped retry for invalid records with validation feedback, and stop with a saved checkpoint on provider quota errors. Preserve existing valid cache keys because records retain the same contract. The previous single-chunk token estimate is historical; batching changes actual usage.

## Phase 1 graph importer - 2026-12-12

Implemented graph-level atomic import and one evidence node per relationship ID, chunk ID and exact quote. Existing stable IDs are preserved and the relationship type comes from the validated model. This keeps Neo4j traversal and evidence lookup compatible with the sample.

## Lesson 6 script organization - 2026-12-12

Use the existing scripts/ directory for runnable GraphRAG exercises. Keep reusable modules under src/. Launch scripts with python -m from the repository root so project imports and root-relative paths resolve.

## P03 - proposed evidence persistence - 2026-12-12

Proposal for review: preserve the direct typed edge and use separately queryable Evidence nodes keyed by an ID derived from relationship ID, chunk ID and exact quote, matching resolver deduplication. Reuse relationship ID to look up evidence. Use an evidence ID uniqueness constraint and write the fact and its supplied evidence in one transaction. Serialized JSON would be simpler to store but require decoding and explicit merge logic. Evidence lookup adds a query pattern. Check first import, replay, second source and forced rollback before adoption.

## P02 - illustrative persistence mapping - 2026-12-12

Status: proposed teaching example only; no learner adoption or implementation. Entity nodes matched by entity_id under a common Entity label, mutable name assigned with SET; PROVIDES edge matched between resolved endpoint nodes with relationship_id. Entity uniqueness constraint shown as an integrity prerequisite. Rationale: directly demonstrate current resolver identities without including evidence or mutable names in matching patterns. Alternative entity-type labels and evidence representation remain open. No schema or architecture change applied; validation pending future approved implementation and duplicate-ingestion tests.


## Observed repository choices — recovered 2026-12-10

These are in-use code/configuration choices, not recovered learner approval or historical rationale. No architecture decision was newly accepted during inspection.

| ID | Status / evidence | Rationale, alternatives, consequences |
|---|---|---|
| R01 | In use: Google GenAI / gemini-3.5-flash-lite in provider/model config; LangChain structured output | Brief proposed Claude; reason for divergence and old artifact provider unknown; no live call validated |
| R02 | In use: constrained software ontology in models/prompts; FastAPI and Pydantic corpus | 8 entity types, 11 schema relation types vs 10 in prompt; historical selection rationale unknown |
| R03 | In use: deterministic alias/type/namespace/name resolution and JSON graph | todos explicitly says retain MVP, integrate corpus-wide before multi-doc Neo4j, defer advanced matching; original discussion/approval unavailable. Alternatives listed in backlog include embedding/fuzzy/LLM resolution; not implemented |
| R04 | In use: hash-based document/chunk/entity/relation IDs, evidence aggregation | Code defines identities; no DB uniqueness or lifecycle migration demonstrated |
| P01 | Proposed next discussion, not approved implementation: resolved graph contract -> corpus-wide identity -> Neo4j boundary | Builds on actual code; discuss alternatives and constraints with learner after Lesson 6 checkpoint, before code |

Validation evidence: MIGRATION_AUDIT.md. Existing learning-first/no-source-edit preferences reconfirmed by current request; AGENTS.md already captures them. Missing historical reasons remain open rather than reconstructed as facts.

## Historical accepted decisions
Not recovered from the original lesson discussion or code. Do not treat the following brief requirements as a record of explicit learner approval or implemented choices.

## Requirements / proposals originating in supplied brief
| ID | Direction | Rationale / verification |
|---|---|---|
| B01 | Hybrid graph and vector retrieval | Test multi-hop advantage against vector baseline; added complexity/cost |
| B02 | Shared stable chunk IDs | Cross-store provenance; verify same chunk identity |
| B03 | Constrained ontology before extraction | Consistency/queryability; validate against corpus/questions |
| B04 | Neo4j MERGE and alias resolution | Repeatable ingestion; evaluate duplicate prevention and false merges/splits |
| B05 | Claude extraction, pgvector/HNSW, FastAPI | Proposed stack from brief; actual adopted technologies unknown |
| B06 | Parameterized approved Cypher templates | Security and reproducibility; test invalid parameters and query boundaries |
| B07 | Citation membership validation | Prevent references to unretrieved evidence; separately assess support |
| B08 | Stratified benchmark | Measure actual accuracy/latency/cost vs baseline; no invented gains |

## Additional proposals (not accepted historical decisions)
Uniqueness constraints and stable IDs, bounded retries, contextual identity evidence beyond embedding similarity, least-privilege graph access, claim support evaluation and ablation tests. Discuss only if not already resolved in actual project.

## Confirmed collaboration decision
Learner explicitly requests learning-first, not vibe coding, and documentation updates after lessons. Source edits require explicit authorization per reconstructed working agreement; original custom instructions unavailable.

## Decision maintenance
On every decision proposal/acceptance/rejection/supersession, append date, ID, context, alternatives, decision, status, acceptance evidence, rationale, trade-offs, implementation references, validation and consequences. Preserve superseded entries. Code can prove a choice is in use, but not its historical rationale. Update architecture/roadmap/status when relevant.
