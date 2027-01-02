# Handoff — resume existing project

## Phase 3 vector path — 2026-12-31

Task 2 was committed as c869e76. Task 3 is complete and uncommitted for review. After review and commit, begin Task 4 by tracing entity mentions to stable IDs and then to directed edges and evidence. The learner verified the live vector embedding smoke check with `uv run python -m evaluation.live_embedding_check`.

## Phase 3 kickoff — 2026-12-31

Task 1 was committed as `3da4958`. Task 2 is complete and uncommitted for learner review. The [classifier](../src/rag/routing.py) distinguishes intentional hybrid from abstention, invalid output, and provider error. The focused tests and full suite passed offline. After the learner's next reply clears Task 2 for commit, resume with [Task 3](../tasks/todo.md#task-3--retrieve-passages-from-a-question) and turn a question into an HNSW lookup. Start the learning review by tracing what happens when the classifier selects graph with a null graph request, then connect the vector question, query embedding, and ranked passages. See [LEARNING_LOG.md](LEARNING_LOG.md) and [DECISIONS.md](DECISIONS.md). The snapshot below records the Phase 2 closeout.

## Current resume snapshot - 2026-12-26

### Next concrete action
Phase 2 is closed with learner sign-off for the 84-chunk corpus. The next session starts with the Phase 3 design for graph, vector, and hybrid routing. Keep exact retrieval as the evaluation reference and use `ef_search=10` as the smallest tested setting that reproduced every exact ranking. See [CURRENT_STATUS.md](CURRENT_STATUS.md) for scores and latency.

Reusable retrieval modules and the loader live in `src/rag/`. Benchmarks and labels live in `evaluation/`, and demos live in `examples/`. From the project directory, run `uv run python -m evaluation.compare_hnsw --check-plan` for the index check or `uv run python -m rag.load_vector_corpus` for the corpus preview.

The application vector path can call `rag.vector_retrieval.retrieve_hnsw(conn, query_vector, k=5)` with a query embedding from the same model as the stored passages. The helper returns passage text and provenance for use by the future router.

### Learning resume point
The last confirmed numbered lesson remains **Lesson 6 — Neo4j and Graph Persistence**. The learner later practiced Phase 2 embedding/provenance/similarity topics; the latest entry is [LEARNING_LOG.md](LEARNING_LOG.md). The pgvector activation/type-check exercise succeeded. The learner explained a design preference for storing content with vectors; schema trade-offs and independent understanding remain to be assessed. Do not invent a Lesson 7 number or infer mastery.

### Engineering checkpoint
- Phase 1 graph acceptance is documented as verified: 84 chunks, 83 valid extraction records, 80 entities, 37 typed relationships, and 53 evidence records; replay created no duplicates and quote provenance was checked.
- The graph writer is `src/graph_insertion/graph_insertion.py` (`write_graph` / `main`); it loads a `ResolvedGraph`, writes entities, typed relationships, and evidence in one Neo4j transaction. The old importer path under `scripts/` is historical documentation and is not the current source path.
- Phase 2 has 84 verified passage rows in `rag`. All 53 saved graph evidence records reference a stored chunk ID. The six-question exact and HNSW evaluation is complete.
- Current Compose declares local Neo4j and PostgreSQL/pgvector services. Do not print or expose `.env` values. Check actual service/runtime state before relying on it.

### Session workflow
Read `AGENTS.md`, this snapshot, `CURRENT_STATUS.md`, the relevant decision, and the actual source before the next task. Check `git status --short`. Implement agreed code changes directly and explain them in small learning steps. Update affected summaries and logs according to `DOCUMENTATION_PROTOCOL.md`.

## Resume here - 2026-12-13

**Next exercise.** The learner verified cosine scores of 0.7165 for the Pydantic question and 0.4550 for the unrelated question against one passage. Add and start the proposed PostgreSQL 16/pgvector Compose service locally, then confirm `vector` is available in the `rag` database. The mentor's Docker Desktop engine access was denied. The proposed Compose definition parsed successfully offline. Extension activation and schema creation follow in a separate step.

**Build checkpoint.** The core Phase 1 corpus is already imported into Neo4j. The learner reran the import and reported zero creations. The read-only check confirmed 80 entities, 37 relationships, and 53 evidence records against the graph JSON and original source chunks.

**Teaching checkpoint.** The Phase 2 introduction traces `Pydantic USES pydantic-core` to `chunk_386246ac5358b86f793f` and maps that passage to a future vector row. Lesson 6 remains the last confirmed numbered lesson.

**First exercise verified.** Learner ran the PowerShell lookup and reported matching IDs, `QuoteInPassage = True`, and `PassageCharacters = 1708`. Walkthrough covers the lookup from the saved graph fact through its evidence to the JSONL record. PostgreSQL setup, schema, retrieval, and evaluation are pending. See [ROADMAP.md](ROADMAP.md) for Phase 2 acceptance criteria.

## Phase 1 core acceptance - 2026-12-13

Learner posted the corpus import and replay: replay processed 80 entities and 37 relationships and created zero entities, relationships or evidence. Mentor read-only checks matched all 80 corpus entity IDs, 37 typed relationships and endpoints, and 53 evidence records in Neo4j, and verified every stored quote against the original identified chunk using validator whitespace rules. Core Phase 1 deliverable verified with deterministic resolution. One invalid extraction was excluded; embedding-based matching and namespace refinement remain deferred. Phase 2 starts with embedding the original chunks while preserving their IDs.

## Phase 1 corpus resolution - 2026-12-13

Verified matching chunk coverage across all three extraction files and resolved the valid records into data/resolved/corpus.json. Output contains 80 entities, 37 relationships and 53 evidence items. Next: import into Neo4j, replay, and check provenance. No model calls or database writes.

## Phase 1 first full document extracted - 2026-12-13

Learner posted live batched run for doc_7a3038a8184f6c10: 57 processed, 56 valid, one invalid, zero failed or unprocessed. Saved JSONL confirms the invalid chunk was rejected for an unsupported model_dump_json quote. Other two documents each have one valid sample record. Next: finish their extraction, then resolve only valid records and report the exclusion. No agent model calls or database writes.

## Phase 1 batched extraction - 2026-12-12

After quota cooldown, run the extraction CLI with --batch-size 6 and --limit 0. Existing cache entries are reused and another 429 stops with a nonzero exit after saving progress. Then review counts and resolve all complete JSONL inputs.

## Phase 1 extraction cost sample - 2026-12-12

Learner supplied one valid extraction from the third document and callback usage of 1,718 input and 328 output tokens on Gemini 3.5 Flash-Lite. Google Gemini Developer API Standard paid prices verified at $0.30 input and $2.50 output per 1M tokens (https://ai.google.dev/gemini-api/docs/pricing). Read-only cache audit: 2 matching entries for 84 chunks. One-sample projection for remaining calls is USD 0.1095, before variation and retries. Next: learner runs full extraction and checks counters before combined resolution and Neo4j replay. No agent model calls.

## Phase 1 live cache and cross-document checkpoint - 2026-12-12

Learner confirmed the repeated one-chunk extraction for a second document was a cache hit with no model call. Offline resolution of the saved extraction inputs to a temporary output yielded 5 entities, 1 relationships, and 1 evidence items. Next: capture input/output token usage on a representative small sample and estimate full extraction cost before bulk ingestion. No additional model calls or Neo4j writes performed in this check.

## Phase 1 multi-file resolution - 2026-12-12

Multi-input resolution completed and verified on a duplicate-file replay. Next Phase 1 step: prepare a representative cost sample and extract the remaining documents, then resolve their JSONL files in one run and validate Neo4j import replay.

## Phase 1 extraction cache verified offline - 2026-12-12

Learner implemented and wired extract_with_cache and stated understanding. Temporary-directory fake-extractor checks verified a cache hit on replay, fresh extraction for changed document hash or model, and no caching of invalid results. No paid calls made. Next Phase 1 exercise: run corpus-wide resolution on saved extraction JSONL files with one shared EntityResolver while preparing a representative cost sample before full extraction.

## Phase 1 validation retry verified offline - 2026-12-12

Learner added extract_with_validation_retry and wired it into the runner. Mock checks passed for valid, invalid-then-valid, and invalid-twice paths and verified call counts. The retry repeats the same prompt; feedback is a proposed improvement. Next learner task: reuse valid chunk results using a versioned cache key that reflects the document and extraction inputs. No paid calls made.

## Phase 1 extraction retry exercise - 2026-12-12

Reviewed extract_chunk and run_extraction. The current runner labels a validation failure invalid after the first result and reports exceptions separately. Teaching exercise: retry an invalid result once and keep the last validation result for inspection, preserving current exception handling. Explicitly excludes provider backoff and cache for this step. Next verify with a fake extractor, then add document-hash caching and estimate live run cost. No source changes or paid extraction.

## Phase 1 graph importer - 2026-12-12

Next Phase 1 step: add extraction retry and document-hash caching, estimate cost on a representative sample, and resolve across documents before corpus import. Graph importer ready for another resolved JSON using --input.

## Phase 1 completion target - 2026-12-12

Learner wants to finish Phase 1 today through the build-along. Verified 84 saved chunks across three documents and two saved extraction records from one document. Read-only Neo4j query found four Entity nodes and one Evidence node. EXPLAIN verified support for parameterized relationship types. Current importer selects only the first edge and hardcodes PROVIDES. Next learner exercise: import every resolved edge with its declared type and verify replay. Remaining Phase 1 gates include multi-document resolution and persistence, extraction retry/cache/cost checks, and end-to-end acceptance. No source changes or live extraction in this checkpoint.

## Lesson 6 Python graph retrieval verified by learner - 2026-12-12

Learner ran uv run python -m scripts.read_graph_evidence with Pydantic and posted the PROVIDES validation fact, a supporting quote, and chunk_13b0edab28c506932b42. This verifies the sample Python retrieval path for one known entity. Next exercise: render a deterministic cited answer and verify the existing empty-result path with an unknown entity before introducing LLM generation. No source edits in this turn.

## Lesson 6 script organization - 2026-12-12

Run the relocated importer with uv run python -m scripts.import_sample_graph. The Python retriever file was not present. Continue the exercise by creating scripts/read_graph_evidence.py and invoking it as a module.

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

Bolt authentication verified. The learner acknowledged the design lesson. Mentor ran a rollback-only Cypher exercise: first write and replay each had 1 edge/1 evidence, then a second chunk gave 1 edge/2 evidence. After explicit rollback a new transaction found no exercise data. Next practical step: walk through a Python writer for the real ResolvedGraph and verify replay across committed transactions in a test instance. Wait for explicit approval before editing source.

## Neo4j exercise preflight - 2026-12-12

Ran docker compose ps -a neo4j. The Docker Desktop Linux engine pipe returned access denied. TCP port 7687 accepted a connection. Neo4j authentication was not verified. Container state remains unknown. No database write or persistence test was performed. Resume by establishing access to the local Neo4j instance, then run the sample import and replay exercise.

## Latest Lesson 6 continuation - 2026-12-12

Evidence nodes and one transaction per fact plus supplied evidence were discussed as a design proposal. Next checkpoint is to review the mapping and test one sample import, identical replay, new evidence, and rollback before bulk ingestion. Repository source edits require explicit approval.

## Latest continuation - 2026-12-12

Lesson 6 now introduces CREATE/MERGE, node identity-only matching, SET mutable properties, entity-ID uniqueness, and matching endpoints before a parameterized PROVIDES relationship MERGE. Teaching templates only: Entity label not an accepted production decision, evidence not yet mapped, no queries executed. Understanding unassessed. Next: evidence storage design and atomic transaction boundary, then small implementation with source-edit approval. Avoid another prerequisite quiz. Inspected compose (Neo4j 5.26 Community configured; localhost ports/named volumes); runtime unverified. No source edits, DB calls or tests.


## Latest clarification - 2026-12-12

Supersedes pending relationship-ID prediction: learner did not know why chunk_id is excluded. Mentor gave two-chunk example distinguishing fact identity from evidence identity; adding chunk_id splits a shared fact across chunks, though identical replay could still deduplicate. Understanding developing, not demonstrated for this distinction. Next: explain database match-or-create using existing stable IDs; no further checkpoint required before explanation. Lesson 6 continues; no source changes or tests/DB calls.


## Latest learning resume - 2026-12-12

Supersedes earlier pending prediction. Learner correctly answered: retain one Pydantic PROVIDES validation relationship and append new supporting evidence. Mentor clarified identical replay deduplication, introduced idempotency and traced source/type/target identity plus chunk/quote evidence matching in current resolver. Understanding demonstrated for aggregation only; Lesson 6 not complete. Pending: learner explains why chunk ID/quotation must not determine relationship ID. Next: review explanation, then database write semantics; no implementation authorized. No new tests, source edits or DB calls. Untracked docker-compose.yml left untouched/unassessed; earlier implementation snapshot is historical.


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
