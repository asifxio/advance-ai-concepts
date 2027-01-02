# Phase 3 task checklist

## Task 1 — Label corpus questions

Use the [learner-reviewed exercise](plan.md#first-exercise) to establish route labels and build a small evaluation set.

**Acceptance criteria**

- [x] Include `graph`, `vector`, and `hybrid` questions with a rationale and expected chunk IDs or graph edges for each answerable item.
- [x] Keep prompt examples separate from scored questions. Include one-hop, two-hop, comparison, aggregation, ambiguous entity, and unsupported cases, with expected graph coverage or outcome recorded separately from route.
- [x] Review the first examples with the learner and settle how intentionally mixed questions are labeled.

**Verification**

- [x] Validate JSON and confirm referenced IDs and graph directions against `data/chunks/` and `data/resolved/corpus.json`. Offline checks covered 14 questions, nine graph relationships, and 14 referenced chunks.

- **Dependencies** None.
- **Likely files** `evaluation/routing_seed.json`, `tasks/plan.md`.
- **Scope** Small.

## Task 2 — Classify with a validated decision

Implement few-shot route selection with a validated decision, graph intent when supplied, and a recorded fallback reason. Follow the existing structured-output pattern and use an injected classifier in tests.

**Acceptance criteria**

- [x] Validate `graph`, `vector`, and `hybrid` decisions and allow only recognized graph intents and bounded inputs.
- [x] Make valid abstention, invalid output, and a classifier call failure select `hybrid`, each with an explicit reason distinct from planned hybrid.
- [x] Keep the graph request empty when no valid graph inputs are available. The decision still carries the route so the future dispatcher can run vectors for hybrid or report a skipped graph lookup.

**Verification**

- [x] All 26 focused tests passed with `uv run --no-cache --offline --no-sync --locked python -m pytest tests/test_routing.py`. The full suite passed all 30 tests with the same options.

- **Dependencies** Task 1 and design review.
- **Likely files** `src/rag/routing.py`, `tests/test_routing.py`.
- **Scope** Small.

## Task 3 — Retrieve passages from a question

Provide a question-to-vector retrieval entry point by reusing the existing HNSW helper and embedding configuration.

**Acceptance criteria**

- [x] Embed with the stored model and `RETRIEVAL_QUERY`, and use the existing HNSW defaults unless the caller specifies valid overrides.
- [x] Return the existing ranked passage records including text, chunk ID, and distance. Expose empty results and failures distinctly for the dispatcher.

**Verification**

- [x] The full offline suite passed all 36 tests, including six vector tests with a fake embedder and store.
- [x] A read-only local PostgreSQL smoke check with an injected saved vector matched all five exact results. The learner ran `uv run python -m evaluation.live_embedding_check`. HNSW matched the exact top five in order and returned both labeled chunks.

- **Dependencies** Task 1 and the Phase 2 vector index.
- **Likely files** `src/rag/vector_retrieval.py`, `tests/test_vector_retrieval.py`.
- **Scope** Small.

## Checkpoint — Labels and independent vector path

- [x] The evaluation split and classification fallback are reviewable offline.
- [x] The full suite and the independent saved-vector PostgreSQL check passed. The learner also verified the live Google embedding and PostgreSQL search.

## Task 4 — Retrieve supported graph paths

Add ID-based graph lookup for outgoing `USES` and bounded `BELONGS_TO` and `EXTENDS` paths using a reviewed, read-only template library. Keep the existing demo entry point compatible.

**Acceptance criteria**

- [ ] Resolve names or aliases to one stable entity ID, using namespace when supplied. Surface missing and ambiguous matches without guessing.
- [ ] Only recognized templates execute, with resolved IDs and bounded parameters. Return directed endpoints, relationship IDs, and supporting quote and chunk provenance for each edge.
- [ ] Retrieve the saved one-hop and two-hop examples, including both edges when they cite the same chunk.

**Verification**

- [ ] Run `uv run --locked pytest tests/test_graph_retrieval.py` for resolution, template dispatch, and result shape.
- [ ] Run independent read-only Neo4j smoke checks and compare results with the saved graph fixture.

- **Dependencies** Tasks 1–2 and the Phase 1 graph import.
- **Likely files** `src/rag/graph_retrieval.py`, `tests/test_graph_retrieval.py`.
- **Scope** Small.

## Task 5 — Compare and count graph relationships

Support the comparison and aggregation cases identified in the labels using bounded queries over reviewed relationship types.

**Acceptance criteria**

- [ ] Verify a two-entity comparison and a relationship count against independently checked expected edges from the saved graph.
- [ ] Scope counts to distinct matching relationships and preserve supporting evidence. Missing entities and truncated results are distinguishable from a verified zero.

**Verification**

- [ ] Run `uv run --locked pytest tests/test_graph_retrieval.py` and read-only smoke checks for the corresponding labeled cases.

- **Dependencies** Task 4.
- **Likely files** `src/rag/graph_retrieval.py`, `tests/test_graph_retrieval.py`.
- **Scope** Small.

## Checkpoint — Independent graph path

- [ ] Run `uv run --locked pytest` and review live graph results against the expected evidence for each supported template.
- [ ] Confirm unsupported graph intents have an explicit outcome before wiring hybrid.

## Task 6 — Dispatch retrieval and retain evidence

Connect the classified route to independently callable retrievers. Group overlapping results and log the decision and what actually happened.

**Acceptance criteria**

- [ ] Graph and vector decisions call only the selected backend. Hybrid attempts both when their inputs are usable and records any skipped path.
- [ ] Group by chunk ID without losing graph quotes, distinct edges, passage text, or distance. Keep successful hybrid results if the other backend fails, and surface total failure.
- [ ] Produce a structured question-level record with decision and reason, elapsed time, backend statuses, and returned evidence IDs.

**Verification**

- [ ] Run `uv run --locked pytest tests/test_retrieval.py` with fake backends, including shared IDs, classifier fallback, missing graph inputs, and partial or total backend failures.

- **Dependencies** Tasks 2–5.
- **Likely files** `src/rag/retrieval.py`, `tests/test_retrieval.py`.
- **Scope** Small.

## Task 7 — Evaluate routing on held-out questions

Add a repeatable evaluation command and record per-question decisions and evidence outcomes for Phase 5.

**Acceptance criteria**

- [ ] Report route match rate and per-route counts, fallback reasons, backend outcomes, and expected evidence coverage independently.
- [ ] Run graph, vector, intentional hybrid, and fallback end to end. Preserve the Phase 2 exact retrieval baseline and record any live checks still pending.

**Verification**

- [ ] Run the planned `uv run --locked python -m evaluation.evaluate_routing` entry point on the scored set when credentials and local stores are available. Review route mismatches separately from misses on the right path.
- [ ] Run `uv run --locked pytest` and `uv build` from `rag/`.

- **Dependencies** Task 6.
- **Likely files** `evaluation/evaluate_routing.py`, `tests/test_routing_evaluation.py`, `docs/IMPLEMENTATION_LOG.md`, `docs/CURRENT_STATUS.md`, `docs/HANDOFF.md`.
- **Scope** Medium.

## Checkpoint — Phase 3 exit

- [ ] All three routes and fallback have traceable evaluation outcomes. Runtime limits and unverified checks are documented.
- [ ] Review the labeled results and Phase 4 handoff with the learner.
