# Learning log — actual progress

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
