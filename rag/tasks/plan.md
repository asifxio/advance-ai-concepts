# Phase 3 query routing plan

Sources: [roadmap](../docs/ROADMAP.md), [original brief](../docs/sources/ORIGINAL_PROJECT_BRIEF.txt), and [proposed routing contract](../docs/DECISIONS.md).

## Goal

Given a question, choose which retrieval path to run, return evidence with traceable chunk IDs, and record what happened. Evaluate route choice separately from retrieval success. The Phase 2 exact cosine benchmark remains the vector reference. Answer generation and citation validation belong to Phase 4.

## What exists today

- [`retrieve_hnsw`](../src/rag/vector_retrieval.py) accepts a query embedding and returns ranked `VectorPassage` records with text and provenance. The existing [exact evaluator](../evaluation/evaluate_exact_retrieval.py) shows how the query is embedded using the stored model and `RETRIEVAL_QUERY`.
- The [graph reader](../src/rag/graph_retrieval.py) has one name-based `PROVIDES` query. The [saved corpus](../data/resolved/corpus.json) has no `PROVIDES` edges. It does contain `Pydantic → USES → pydantic-core` and `model_validate → BELONGS_TO → BaseModel → BELONGS_TO → Pydantic`, with matching intermediate IDs. The [graph writer](../src/graph_insertion/graph_insertion.py) stores aliases, namespaces, stable IDs, and evidence linked by `relationship_id`.

## First exercise

Label each question by the evidence that would answer it. A graph label describes the shape of the evidence we want. A graph edge may still have the same source passage that vector search can find.

| Question | Learner's route | Saved evidence |
| --- | --- | --- |
| How can I create a Pydantic model from trusted data and skip validation? | `vector` | Existing exact-retrieval labels `chunk_03e1a40588f03235d6eb` and `chunk_72a3cc0f10333ec9eeaf`. |
| How is `model_validate` connected to Pydantic in the saved graph? | `graph` | The two `BELONGS_TO` edges via `BaseModel` both cite `chunk_c32e965ae7c3f9f90755`. |
| Which component handles Pydantic validation, and how can I create a model from trusted data without invoking validation? | `hybrid` | The `USES` edge to `pydantic-core` cites `chunk_386246ac5358b86f793f`. The `model_construct()` instructions are in the vector labels from the first row. |

The learner confirmed these routes. The [seed fixture](../evaluation/routing_seed.json) separates the three calibration examples from 11 held-out questions. Only `calibration` is eligible for the classifier prompt. `expected_route` describes the evidence the question calls for. `graph.expected_outcome` can still be `ambiguous_entity` or `unsupported_template` for a correctly classified graph question. Each path lists relationship IDs in traversal order. Use the saved edges to check their source chunks, and score the passage IDs independently for vector and hybrid questions.

## Proposed design

- Validate the few-shot classifier's route and graph intent before dispatch. The first confidence policy can use explicit model abstention, with invalid output and classifier failure also falling back to `hybrid`. Record the fallback reason separately from intentional hybrid. Treat a model's uncertainty signal as a heuristic and measure it on the labeled set.
- Resolve graph mentions to stable IDs using saved names, aliases, and namespace when available. Resolve a unique match or report missing or ambiguous. Select Cypher from a reviewed template registry with bounded parameters. A fallback can request both retrieval paths even when there is no usable graph intent. In that case report why graph execution was skipped and still run vectors.
- Start graph coverage with outgoing `USES` and bounded `BELONGS_TO` and `EXTENDS` paths. The held-out inheritance question uses `EXTENDS` so the calibration membership path stays out of the scored set. For comparison, find the shared `USES` target of `create_item` and `update_item`. For aggregation, count the direct incoming `BELONGS_TO` edges to Pydantic (two in the saved artifact). Check direction and supporting evidence, including cases where multiple edges cite the same chunk.
- Reuse HNSW for application retrieval. Group overlapping graph and vector results by `chunk_id` in hybrid while retaining vector scores and every distinct graph fact and quote. Report executed paths and outcomes independently, including empty, skipped, and failed paths.
- Write structured records for the controlled evaluation with question ID and text, chosen and expected routes, reason, per-path outcome, evidence IDs, and elapsed time. Keep credentials and provider error bodies out of the report.

## Order of work

1. Draft corpus-backed labels and reserve scored examples.
2. Verify routing decisions and fallback offline.
3. Verify the vector path with a fake embedder and a read-only smoke check when the service is available.
4. Verify graph entity resolution and the initial read-only graph templates.
5. Add evidence-backed graph comparison and aggregation templates.
6. Join the paths, retain provenance, and log outcomes.
7. Score routing and check evidence before the handoff to Phase 4.

See the [task checklist](todo.md) for dependencies, acceptance criteria, and verification commands.

## Risks and open decisions

| Risk | Mitigation |
| --- | --- |
| Few-shot examples leak into the scored set. | Review both sets before evaluating and keep paraphrases of the same question together. |
| Incorrect or incomplete extracted edges make a graph answer misleading. | Confirm endpoints, direction, and supporting quotes. Scope counts to the saved graph and include the matching edges. |
| Uncertainty causes excessive hybrid fan-out. | Record fallback volume and reasons alongside classification errors and per-path timings. Revisit confidence after measuring. |
| One store fails or a mention is ambiguous. | Preserve evidence from the other store on hybrid requests and record the actual status of each path. |

The three calibration routes are confirmed and the held-out evidence was checked against the saved files. Define the classifier's validation and fallback behavior in Task 2.
