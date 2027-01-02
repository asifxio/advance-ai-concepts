# Learning log — actual progress

## Phase 3 vector path — 2026-12-31

Task 3 traced a question through the stored embedding model, query task type, and HNSW ranking. Offline tests distinguished empty results from provider and database failures. The learner has not yet been assessed on this path.

## Phase 3 classifier decisions — 2026-12-31

Discussed the distinction between choosing the right evidence route and having usable input for that route. The implementation exercise binds three calibration examples to a structured classifier, validates the graph request separately, and keeps intentional hybrid distinct from three fallback reasons. Offline tests exercised these paths. Learner reasoning about abstention and missing graph inputs remains to be assessed. Next learning step is to trace a vector question through the query embedding into the ranked passages. No numbered lesson assigned.

## Phase 3 routing labels — 2026-12-31

The learner assigned vector to the `model_construct()` question, graph to the `model_validate` path, and hybrid to the mixed validation question. These are the three calibration entries in the [routing seed](../evaluation/routing_seed.json). The held-out set separates expected route from graph outcome. For example, an unqualified `BaseModel` question still calls for graph evidence even though two saved nodes match the name. The learner demonstrated route selection on the three exercise prompts. Ability to explain classification fallback remains to be assessed in Task 2. No numbered lesson assigned.

## Phase 3 kickoff — 2026-12-31

Introduced graph, vector, and hybrid routing using relationship, definition, and mixed questions about the current corpus. First exercise: label examples by the evidence needed to answer them. Learner reasoning and exercise results are pending. Next, review those labels and turn them into a small router evaluation set. No numbered lesson assigned.

Prepared three [draft exercise questions](../tasks/plan.md#first-exercise) using the existing `model_construct()` labels, the two edges from `model_validate` to Pydantic through `BaseModel`, and the `USES` edge to `pydantic-core`. The same chunk supports both edges in the two-hop example. The next exercise is to explain why each evidence shape fits its route and how hybrid can preserve graph and passage evidence even when the chunk ID is shared. Learner labels and understanding remain unassessed.

## Phase 2 closeout

Completed the engineering acceptance checks for shared IDs, labeled recall, HNSW overlap, and warm SQL latency. The learner verified the earlier corpus load and exact scores. The assistant ran the closing comparison and provenance check. Broader independent understanding remains unassessed. Next learning step is to distinguish the question types handled by each Phase 3 retrieval route.

## Phase 2 HNSW planner behavior

The learner reported successful index creation followed by the planner guard rejecting the query. Adding transaction scoped planner settings allowed live verification of the HNSW plan. All tested settings agreed with exact search on the small seed set. Next, discuss why identical rankings at 84 chunks do not establish a production setting or a latency result.

## Phase 2 HNSW comparison build step

Prepared a comparison that varies how many candidates HNSW considers during search. It reports recall against the human labels and overlap with exact cosine neighbors at each cutoff. The local index and live scores are pending. Next, compare the ranked lists and see whether changing ef_search affects either score on this corpus.

## Phase 2 exact retrieval baseline completed

The learner reported the three live recall scores. At rank one, the score reached the maximum possible for four questions with one label and two with two labels. One secondary label remained outside the top three and all labels appeared in the top five. Next, distinguish label recall from agreement with exact neighbors in the HNSW comparison.

## Phase 2 exact Recall@k baseline

The learner shared evidence of the full 84 chunk load with two embeddings reused. The next exercise uses six questions labeled before seeing rankings to measure the fraction of labeled relevant passages recovered at each cutoff. The seed labels are provisional and scores are pending. Next, interpret live misses before comparing HNSW.

## Phase 2 corpus loading build step

The loader uses the existing chunk ID as the lookup key and requires the stored model to match the trial before reusing a vector. It reverses graph entity provenance once and commits each batch so a rerun can skip previously saved work. Offline replay was demonstrated. Next, inspect the live preview and run the corpus load when authorized.

## Phase 2 two passage ranking completed

The learner posted both ranked pairs from PostgreSQL. The more relevant passage had the lower distance for each question. The exercise demonstrated how cosine distance orders results in SQL. Next, discuss how a labeled set and exact search establish a baseline before evaluating HNSW.

## Phase 2 two passage ranking exercise

Discussed why ranking requires a contrasting passage and how cosine distance relates to cosine similarity. The learner asked Codex to implement agreed code changes and then explain them. The sample script is ready for the learner to compare the rankings. No live result or assessment has been recorded.

## Phase 2 first real vector row

The learner verified the empty table baseline and posted the expected summary for the first real chunk row. Reviewed how a parameterized insert combines the saved passage, document metadata, resolved entity IDs, and a passage embedding. Next, inspect the stored text and IDs, then test exact vector ranking with more than one passage.

## Phase 2 chunk table design and creation

The learner correctly explained that a primary key permits one row per chunk and chose to replace the current embedding when changing models. Reviewed constraints and how resolved entities map to chunks through `source_chunk_ids`. The learner reported creating `chunk_embeddings`. Next, assemble and read back one real row.

## Phase 2 pgvector activation and content-storage decision - 2026-12-26

Learner ran `CREATE EXTENSION IF NOT EXISTS vector`; DBeaver showed zero updated rows. A `vector(3)` cast returned `[1,2,3]`, and `pg_extension` query showed `rag`, `vector`, version `1.0.0`. Exercise succeeded. Explained that the embedding is not reversible text and that retrieval uses `chunk_id` to locate source content. Learner chose to store content alongside vectors, consistent with direct passage return; the schema has not been created and table/version trade-offs remain to be discussed. Understanding of the database mechanics is not yet assessed. Next: design one-row-per-chunk contract using actual chunk fields and shared `chunk_id`, then review the learner's reasoning before writing any schema.

## Phase 2 pgvector activation exercise - 2026-12-17

Learner reported completing DBeaver setup. Introduced database-level extension activation and a `vector(3)` cast to check the type before defining the 768-dimensional chunk schema. Exercise results and understanding remain unassessed. Next: review the vector cast output.

## Phase 2 similarity exercise verified by learner - 2026-12-13

Learner ran the comparison and reported 0.7165 for the Pydantic question and 0.4550 for the unrelated question against the same source passage. Observed ordering matched the exercise prediction. One passage and two questions demonstrate the comparison mechanics. Retrieval across passages and learner interpretation remain unassessed. Next exercise: start PostgreSQL with the pgvector image and check extension availability.

## Phase 2 first live embedding - 2026-12-13

Learner ran the single-passage exercise and supplied the expected chunk ID, 1708 characters, 768 vector dimensions, and five sample values. Successful execution demonstrated. Introduced cosine similarity as a comparison of vector directions. Next exercise compares a related and an unrelated query against the same passage. Similarity scores and learner interpretation are pending.

## Phase 2 sample embedding exercise - 2026-12-13

Introduced the single-passage `embed_documents` call, the document retrieval task type, configurable output dimensions, and the difference between passage character count and vector length. The sample reads the original JSONL chunk and copies its ID into the output. Learner live results and understanding remain unassessed. Next: review the measured vector length and preview values.

## Phase 2 provenance exercise verified by learner - 2026-12-13

Learner ran the PowerShell lookup and reported matching graph and intended vector row IDs (`chunk_386246ac5358b86f793f`), `QuoteInPassage = True`, and `PassageCharacters = 1708`. Learner asked how the command works. Walkthrough covers reading the resolved graph JSON, selecting the relationship and its first evidence item, parsing JSONL line by line, and finding the original passage by ID. Successful execution demonstrated. Independent explanation remains unassessed. Next: choose a model and measure one embedding's dimension from the full passage text.

## Phase 2 introduction - 2026-12-13

Introduced passage and query embeddings, similarity-based ranking, vector dimension, and the shared chunk ID used to connect source provenance and retrieval. The worked example maps the original passage for `Pydantic USES pydantic-core` to a future vector record. Lesson 6 remains the last confirmed numbered lesson.

First exercise: follow the saved corpus evidence to `chunk_386246ac5358b86f793f` in the original JSONL and check that the quote occurs in the passage. Mentor verified the read-only lookup. Learner output and understanding are unassessed. Next: review the learner's result, then choose a model and inspect one embedding's dimension before defining the schema.

## Lesson 6 practical checkpoint - 2026-12-13

**Neo4j and Graph Persistence.** Covered stable IDs, source provenance, `MERGE`, transactions, batch extraction, caching, and cross-document resolution. The learner identified request-per-minute exhaustion with one call per chunk and ran batched extraction successfully. The learner explained that extraction reads chunk files and creates extraction files, then supplied the zero-creation replay output from the corpus import.

**Evidence of understanding.** The learner distinguished the data at each pipeline stage and executed a reproducible persistence check. Broader independent implementation has not been assessed.

**Next.** Introduce embeddings and similarity for Phase 2 on a few original chunks, with the same chunk IDs. The next original lesson number remains unrecovered.

## Phase 1 core acceptance - 2026-12-13

Learner posted the corpus import and replay: replay processed 80 entities and 37 relationships and created zero entities, relationships or evidence. Mentor read-only checks matched all 80 corpus entity IDs, 37 typed relationships and endpoints, and 53 evidence records in Neo4j, and verified every stored quote against the original identified chunk using validator whitespace rules. Core Phase 1 deliverable verified with deterministic resolution. One invalid extraction was excluded; embedding-based matching and namespace refinement remain deferred. Phase 2 starts with embedding the original chunks while preserving their IDs.

## Phase 1 corpus resolution - 2026-12-13

Verified matching chunk coverage across all three extraction files and resolved the valid records into data/resolved/corpus.json. Output contains 80 entities, 37 relationships and 53 evidence items. Next: import into Neo4j, replay, and check provenance. No model calls or database writes.

## Phase 1 first full document extracted - 2026-12-13

Learner posted live batched run for doc_7a3038a8184f6c10: 57 processed, 56 valid, one invalid, zero failed or unprocessed. Saved JSONL confirms the invalid chunk was rejected for an unsupported model_dump_json quote. Other two documents each have one valid sample record. Next: finish their extraction, then resolve only valid records and report the exclusion. No agent model calls or database writes.

## Phase 1 batched extraction - 2026-12-12

Learner diagnosed request-per-minute exhaustion with one call per chunk. Grouping reduces request count while retaining per-chunk identity and provenance. Mentor implemented and verified offline; learner live batch still pending.

## Phase 1 extraction cost sample - 2026-12-12

Learner supplied one valid extraction from the third document and callback usage of 1,718 input and 328 output tokens on Gemini 3.5 Flash-Lite. Google Gemini Developer API Standard paid prices verified at $0.30 input and $2.50 output per 1M tokens (https://ai.google.dev/gemini-api/docs/pricing). Read-only cache audit: 2 matching entries for 84 chunks. One-sample projection for remaining calls is USD 0.1095, before variation and retries. Next: learner runs full extraction and checks counters before combined resolution and Neo4j replay. No agent model calls.

## Phase 1 live cache and cross-document checkpoint - 2026-12-12

Learner confirmed the repeated one-chunk extraction for a second document was a cache hit with no model call. Offline resolution of the saved extraction inputs to a temporary output yielded 5 entities, 1 relationships, and 1 evidence items. Next: capture input/output token usage on a representative small sample and estimate full extraction cost before bulk ingestion. No additional model calls or Neo4j writes performed in this check.

## Phase 1 multi-file resolution - 2026-12-12

Learner requested help placing the changes. Mentor implemented the multi-input runner with one resolver outside the file loop and verified that repeated evidence is deduplicated across inputs. Learner application not yet assessed. Continue with extraction cost plan.

## Phase 1 extraction cache verified offline - 2026-12-12

Learner implemented and wired extract_with_cache and stated understanding. Temporary-directory fake-extractor checks verified a cache hit on replay, fresh extraction for changed document hash or model, and no caching of invalid results. No paid calls made. Next Phase 1 exercise: run corpus-wide resolution on saved extraction JSONL files with one shared EntityResolver while preparing a representative cost sample before full extraction.

## Phase 1 validation retry verified offline - 2026-12-12

Learner added extract_with_validation_retry and wired it into the runner. Mock checks passed for valid, invalid-then-valid, and invalid-twice paths and verified call counts. The retry repeats the same prompt; feedback is a proposed improvement. Next learner task: reuse valid chunk results using a versioned cache key that reflects the document and extraction inputs. No paid calls made.

## Phase 1 extraction retry exercise - 2026-12-12

Reviewed extract_chunk and run_extraction. The current runner labels a validation failure invalid after the first result and reports exceptions separately. Teaching exercise: retry an invalid result once and keep the last validation result for inspection, preserving current exception handling. Explicitly excludes provider backoff and cache for this step. Next verify with a fake extractor, then add document-hash caching and estimate live run cost. No source changes or paid extraction.

## Phase 1 graph importer - 2026-12-12

Learner requested the full importer in the Python file. Mentor completed and verified the transaction-based batch importer. Learner application not yet assessed. Next build-along step is extraction retry and caching.

## Lesson 6 Python graph retrieval verified by learner - 2026-12-12

Learner ran uv run python -m scripts.read_graph_evidence with Pydantic and posted the PROVIDES validation fact, a supporting quote, and chunk_13b0edab28c506932b42. This verifies the sample Python retrieval path for one known entity. Next exercise: render a deterministic cited answer and verify the existing empty-result path with an unknown entity before introducing LLM generation. No source edits in this turn.

## Lesson 6 script organization - 2026-12-12

Learner proposed organizing runnable exercises in a folder. Explained scripts/ versus src/ and module execution from the project root. Importer moved with contents preserved. Next exercise: Python graph retriever in scripts/.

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

Mentor demonstrated a live rollback-only Neo4j exercise. Counts were 1 edge/1 evidence on first write and replay, 1 edge/2 evidence after a second chunk, and zero practice data after rollback. Acknowledgment only from learner; independent implementation remains unassessed. Next: connect the real ResolvedGraph to a Python transaction and verify committed replay in a test instance.

## Lesson 6 evidence persistence - 2026-12-12

Introduced a proposed evidence node per relationship ID, chunk ID and exact quotation. Preserve the direct PROVIDES edge for traversal and keep document ID and confidence on the evidence record. Explain Neo4j property type limits and atomic writes for one fact and its supplied evidence. Worked example covers replay, another chunk, and rollback. Learner application remains unassessed.

## Lesson 6 - repeatable Neo4j writes introduced - 2026-12-12

Learner asked what comes next. Mentor introduces Cypher CREATE versus MERGE, Entity label/entity_id identity, SET for mutable name, unique entity_id constraint, and MATCH endpoints before MERGE of a directed PROVIDES edge keyed by relationship_id. Queries are parameterized teaching templates, not executed or accepted production schema. Uses existing resolved graph identities; omits evidence persistence deliberately pending model discussion. Explains why mutable names stay outside MERGE identity. Official Neo4j 5 MERGE and constraints docs consulted to match compose's configured major version. Understanding introduced/unassessed; no learner exercise or execution claimed.

Inspected docker-compose.yml: neo4j:5.26-community, localhost mappings 7474/7687, named data/log volumes, password via environment variable. Did not inspect secrets, start Docker, connect, execute queries, run tests or modify source/config. Next: explain evidence storage model and transaction boundary, then guide a small end-to-end persistence implementation only with source-edit approval. Lesson 6 remains incomplete.


## Lesson 6 clarification - 2026-12-12

Learner answered "I don't know" to why chunk_id should be excluded from relationship identity. Mentor explains with two chunks supporting Pydantic PROVIDES validation: source/type/target remain identical, but adding chunk_id to the ID inputs creates different identities for the same fact. Evidence identity and relationship identity serve different purposes. For this project's aggregated relationship model, preserve one relationship and retain separate supporting evidence. Identical replay can still deduplicate even with a chunk-scoped ID; the specific defect is splitting the same fact across different chunks. Understanding remains developing; no successful learner application of this distinction yet. Next: connect stable relationship identity to database match-or-create behavior, without another prerequisite quiz. No source changes, tests or DB calls.


## Lesson 6 checkpoint - 2026-12-12

Learner correctly predicted one Pydantic PROVIDES validation relationship with new evidence added alongside earlier evidence. Evidence: current chat answer. Working understanding demonstrated for relationship aggregation; identical-input evidence deduplication and entity count were not independently stated. Mentor clarified expected sequence for this isolated fact: 2 entities/1 relationship/1 evidence, unchanged on identical replay, then 2 entities/1 relationship/2 evidence items for a second supporting chunk.

Read current EntityResolver.process_record: relationship identity depends on source ID, type and target ID; evidence deduplication compares chunk_id and quotation; aggregation applies within the same resolver instance. Introduced idempotency for identical input and the distinction between adding new evidence and replaying existing evidence. No database behavior or general learner mastery verified. No source changes, tests or database calls in this turn.

Lesson paused at follow-up prediction: why must evidence/chunk ID stay outside relationship identity? Next: review answer, then map stable identities and evidence to repeatable database writes before implementation. Existing source-edit permission requirement remains. Git reports an untracked docker-compose.yml; not inspected or modified, so external DB setup/state remains unassessed. Historical implementation validation remains dated 2026-12-10.


## Mentor-led resume - 2026-12-10

Learner requested mentor-led continuation after inspecting relevant Markdown and the last chat. Read project instructions, learning/status/handoff/decision/architecture documents, resolver models/code/runner, todos and saved graph; retrieved recent conversation context. Latest recovered chat confirms Lesson 6 but not its exact historical subtopic. Do not ask learner to reconstruct that history again.

Lesson 6 remains in progress. New resumption checkpoint: resolved graph -> persistent graph, using saved Pydantic PROVIDES validation edge, entity/relationship IDs and evidence. Introduce identity resolution versus persistence and provenance. Exercise: predict graph/evidence counts when the same fact appears in another chunk with the same resolved identities. Answer and mastery pending; no source changes or tests performed in this continuation.

Next: review prediction, then explain repeatable writes, uniqueness and transaction boundaries before implementation. Preserve numbering. Ontology/industry question in todos remains open. This entry records a new bridge, not recovered historical lesson coverage.


## Continuity confirmation — 2026-12-10

Learner reconfirmed latest studied lesson: **Lesson 6 — Neo4j and Graph Persistence** in current migration request. Original numbering preserved; no new lesson taught or completed during repository inspection. No transcript found in inspected workspace or available saved-file/conversation searches; exact subtopic/exercise, lesson date, outcomes and mastery remain unknown. Code and passing tests do not establish learner understanding.

Next learning checkpoint: ask which last Lesson 6 explanation/exercise was actually reached (Neo4j concepts/Cypher/schema/connection/writer are possible prompts, not claims of coverage). Resume from learner's answer or original transcript, without restarting Lessons 1–5 or inventing Lesson 7. Engineering evidence is recorded separately in IMPLEMENTATION_LOG.md and MIGRATION_AUDIT.md. Unanswered question already present in todos: how industry handles Graph RAG beyond a constrained domain ontology; no evidence it has been answered.

## Current checkpoint (confirmed 2026-12-09)
**Latest lesson studied: Lesson 6 — Neo4j and Graph Persistence.**
Source: learner explicitly stated “The last thing I learnt was **Lesson 6 — Neo4j and Graph Persistence.**” in the migration conversation.

- Status: studied, as reported by learner. Exact completion status, subtopics, exercises, outputs and understanding level are not recovered.
- Next starting point: resume the existing Lesson 6 sequence from its original stopping point. Recover the original lesson transcript if available; otherwise establish the precise stopping point with a focused discussion, without automatically reteaching earlier lessons.
- Do not invent Lesson 7 or assume Phase 1 is complete. Lesson numbers and implementation phases are separate.

## Recovered history
| Lesson | Original title | Evidence / status |
|---|---|---|
| 1–5 | Not recovered | Earlier numbered lessons implied by Lesson 6; titles, attendance, completion and mastery not confirmed |
| 6 | Neo4j and Graph Persistence | Latest studied lesson, explicitly confirmed; detailed content missing |

## Lesson 6 — record
- Date studied: unknown (confirmation date above is not lesson date).
- Concepts actually covered: not recovered. The title alone confirms the subject area, not individual concepts.
- Practical exercises/code examined: not recovered.
- Actual outcomes: not recovered.
- Learner understanding: unassessed; no teach-back evidence supplied.
- Misconceptions and unresolved questions: not recovered.
- Resume: recover lesson transcript and exact last subtopic/exercise; if unavailable ask a focused checkpoint question, not a full restart.

## Lesson update rule (mandatory)
Every time a lesson finishes, update this file with its number, title, concepts covered, practical exercises, understanding level, and precise next starting point. Also record interrupted lessons before switching context. Preserve historical entries; update the current checkpoint at the top and synchronize CURRENT_STATUS and HANDOFF.

### Subsequent lesson entry format
Date and original lesson number/title; completed or paused; concepts actually taught (mechanisms, why, how, alternatives); project relevance; exact examples/files/symbols; exercises attempted and actual outputs; learner explanation or predicted behavior; misunderstandings corrected; understanding level (unassessed/developing/working/independent) and supporting evidence; open questions; exact next starting point. Mark unavailable details explicitly. Do not treat generated code or an assistant explanation as learner mastery.
