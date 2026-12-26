# Project Overview
# Knowledge Graph RAG for Enterprise Data

## Delivery progress · 2026-12-13

The core Phase 1 deliverable has been verified on the three-document software documentation corpus. The 84 source chunks produced 83 valid extractions, which resolved to 80 entities, 37 typed relationships, and 53 evidence records. The graph is queryable in Neo4j and the same import can be replayed without duplicates. The extraction runs used Gemini through LangChain. The technology stack and roadmap below describe the original target.

The current resolver uses deterministic name, type, and namespace rules. Embedding-based entity matching and namespace refinement remain deferred. Phase 2 is the next implementation milestone. See [CURRENT_STATUS.md](CURRENT_STATUS.md) and [ROADMAP.md](ROADMAP.md).

**Original target stack:** Python · Neo4j · LangChain · Claude API · PostgreSQL · pgvector · FastAPI
**Estimated build time:** 3–4 weeks, part time  
**Project type:** Hybrid Graph Retrieval-Augmented Generation (GraphRAG)

**Current implementation orientation:** Python 3.14+ with `uv`; LangChain configured for Google GenAI/Gemini; Neo4j graph persistence; PostgreSQL/pgvector setup and a single-passage embedding exercise. The target Claude API and complete vector/RAG/API pipeline are not the current implemented stack. See [ARCHITECTURE.md](ARCHITECTURE.md) and [CURRENT_STATUS.md](CURRENT_STATUS.md) for current evidence.

---

## 1. Project Summary

Build a hybrid Retrieval-Augmented Generation system that combines a knowledge graph with vector search to answer questions about enterprise data.

The system will extract entities and relationships from a document corpus, store them in Neo4j, and build a parallel vector index using PostgreSQL and pgvector. At query time, it will determine whether a question is best answered through graph traversal, vector retrieval, or a combination of both.

The final system will expose a FastAPI endpoint that returns grounded answers with validated citations.

The central engineering challenge is to solve questions that require reasoning across multiple connected entities and relationships—not just retrieving a semantically similar paragraph.

## 2. Why This Project Matters

Almost every candidate building RAG systems has implemented vector retrieval. Far fewer have built retrieval systems that can answer questions requiring two or three hops across related entities.

Traditional vector RAG is effective at finding passages that are semantically similar to a question. However, semantic similarity alone does not reliably establish connections between multiple entities, follow relationship chains, or aggregate information across a network of related facts.

This project demonstrates an understanding of:

- Where embedding-based retrieval works well.
- Where vector retrieval struggles with multi-hop questions.
- How to represent entities and relationships explicitly.
- How to combine graph traversal with semantic retrieval.
- How to control LLM-generated database queries.
- How to ground generated answers in verifiable source material.
- How to measure whether GraphRAG actually improves retrieval quality.

The objective is to demonstrate practical engineering knowledge, not simply familiarity with RAG terminology.

---

## 3. Target System Architecture

The system consists of two complementary retrieval stores that share the same source chunk identifiers.

**Knowledge graph — Neo4j**

Stores:
- Entities.
- Relationships between entities.
- Entity aliases and canonical identities.
- Relationship provenance.
- Source chunk identifiers.
- Confidence information.

**Vector database — PostgreSQL with pgvector**

Stores:
- Document chunk embeddings.
- Original chunk identifiers.
- Document and section metadata.
- Dates.
- Entity IDs mentioned in each chunk.

**Query processing and orchestration**

LangChain and the Claude API support:
- Entity and relationship extraction.
- Entity resolution.
- Question classification and routing.
- Answer generation.

**API layer — FastAPI**

Exposes the question-answering functionality and returns answers with validated citations.

### High-level retrieval flow

1. A user submits a question.
2. A lightweight router classifies the question.
3. The system selects graph retrieval, vector retrieval, or both.
4. The graph path resolves entities and executes a predefined Cypher query template.
5. The vector path retrieves relevant document chunks.
6. Both retrieval results are merged, deduplicated, and converted into grounded context.
7. The LLM generates an answer with citations.
8. Citation validation checks that every cited chunk was actually retrieved.
9. The API returns the validated answer.

**Key architectural principle:** The graph and vector database must share chunk IDs. This creates a connection between structured relationships and the original source text.

---

## 4. Implementation Roadmap

### Phase 1 — Extract Entities and Relationships into Neo4j

**Objective:** Transform an unstructured document corpus into a structured knowledge graph.

#### 1.1 Select a suitable document corpus

Choose documents that contain meaningful relationships.

Suitable examples:
- SEC filings.
- Internal company wikis.
- Research papers with citations.
- Product documentation containing dependency chains.

A collection of unrelated blog posts is unsuitable because it may not contain enough meaningful relationships to justify graph retrieval.

#### 1.2 Define a constrained ontology

Before writing extraction code, define the graph schema.

Target:
- 5–10 entity types.
- 8–15 relationship types.

The ontology must be constrained enough to support predictable graph queries.

An unrestricted instruction to extract every possible entity and relationship can produce an inconsistent graph that is difficult to query.

#### 1.3 Chunk documents and extract structured information

Split the source documents into chunks.

Use Claude to extract entities and relationships from each chunk, returning a strict structured schema containing:

- Entity type.
- Canonical entity name.
- Relationship type.
- Source chunk ID.
- Confidence score.

Validate every extraction response against the expected schema and retry failed responses.

#### 1.4 Implement entity resolution

Entity resolution is one of the most important parts of the project.

The same real-world entity may appear under different names:

- Acme Corp.
- Acme Corporation.
- ACME.

These references should resolve to one canonical graph node rather than creating separate disconnected entities.

The intended approach includes:
- Name normalization.
- Similarity comparison using embeddings.
- A tuned similarity threshold.
- An alias list stored on the canonical entity node.

The objective is to avoid duplicate entities while preventing unrelated entities from being incorrectly merged.

#### 1.5 Persist the graph

Write entities and relationships to Neo4j using `MERGE` rather than `CREATE`.

This makes repeated ingestion idempotent: running ingestion again should not create duplicate nodes and relationships.

Every relationship must retain its source chunk ID so that the system can trace a graph fact back to the document passage that supports it.

#### 1.6 Control extraction costs

Before processing the full corpus:
- Estimate extraction cost per document.
- Run a representative sample.
- Cache extraction results using document hashes.
- Avoid paying for repeated extraction of unchanged documents.

**Phase 1 deliverable:** A structured, queryable Neo4j knowledge graph with entity resolution, relationship provenance, and repeatable ingestion.

---

### Phase 2 — Build the Vector Index Alongside the Graph

**Objective:** Create a semantic retrieval system that works alongside the knowledge graph.

#### 2.1 Generate embeddings

Generate embeddings for the same document chunks used during graph extraction.

Store them in PostgreSQL using pgvector.

Each vector record should contain:
- Chunk ID.
- Document ID.
- Section path.
- Document date.
- Entity IDs mentioned in the chunk.
- Original chunk content, so a vector search result can return its source passage directly.
- Embedding vector.

The vector record retains the same `chunk_id` as graph evidence. Storing content with the vector is the accepted project design; the exact relational schema and update/version strategy remain to be designed.

#### 2.2 Maintain shared chunk identifiers

The graph and vector stores must use the same chunk IDs.

This shared identifier is fundamental to the architecture.

It enables:
- Moving from a graph relationship to the original source text.
- Moving from a retrieved passage to the graph neighborhood around its entities.
- Combining structured graph facts with supporting document evidence.
- Validating citations against retrieved source chunks.

#### 2.3 Configure vector indexing

Use HNSW indexing in pgvector.

Tune `ef_search` and evaluate retrieval quality using a small labeled dataset.

Measure Recall@k before building the query router.

The principle is straightforward: retrieval quality should be measured before additional orchestration logic is built on top of it.

**Phase 2 deliverable:** A functioning vector retrieval system in pgvector, aligned with the graph through shared chunk IDs and evaluated using Recall@k.

---

### Phase 3 — Route Questions to the Correct Retrieval Path

**Objective:** Determine whether each question should use graph retrieval, vector retrieval, or both.

#### 3.1 Implement a lightweight query router

Use a small model call with a few-shot prompt.

The router should return an enum identifying the appropriate retrieval path.

A low-confidence result should trigger a fallback that executes both retrieval paths and merges their results.

#### 3.2 Define routing rules

| Question type | Preferred retrieval path |
|---|---|
| Connection questions | Graph |
| Multi-hop relationship chains | Graph |
| Comparisons across entities | Graph |
| Aggregations over relationships | Graph |
| Definitions | Vector |
| Policy lookups | Vector |
| Single-fact questions | Vector |
| Low-confidence classification | Both |

The routing decision should be based on the information structure required to answer the question, not simply on the question's wording.

#### 3.3 Implement safe graph querying

The graph retrieval path should:

1. Extract entities from the question.
2. Resolve those entities to canonical graph node IDs.
3. Identify the appropriate query type.
4. Select a predefined, parameterized Cypher query template.
5. Populate the template with validated parameters.
6. Execute the query against Neo4j.

**Security requirement:** Never allow the LLM to generate arbitrary raw Cypher and execute it directly against the database.

Instead:
- Maintain a library of predefined query templates.
- Associate templates with supported query types.
- Allow the model to identify the query type and supply parameters.
- Validate parameters before execution.

This protects the database and makes retrieval behavior more reproducible.

#### 3.4 Log routing decisions

Record every routing decision, including:
- Original question.
- Selected retrieval path.
- Router confidence.
- Whether the fallback was triggered.
- Retrieval outcome.

These logs will be needed to evaluate routing behavior and analyze system performance in Phase 5.

**Phase 3 deliverable:** A query router that selects graph, vector, or hybrid retrieval and executes graph queries through controlled Cypher templates.

---

### Phase 4 — Merge Retrieval Results into a Grounded Answer

**Objective:** Combine graph traversal and vector retrieval into a single coherent, evidence-based answer.

#### 4.1 Convert graph paths into readable statements

Graph traversal returns paths and relationships. Vector search returns document passages.

Raw graph triples can produce awkward or difficult-to-understand prompt context.

Convert graph paths into readable factual statements before passing them to the LLM.

#### 4.2 Merge and deduplicate context

Combine:
- Graph-derived facts.
- Retrieved vector passages.

Deduplicate overlapping information.

Assemble the final context with explicit labels distinguishing graph-derived facts from retrieved document passages.

This preserves the origin of each piece of evidence.

#### 4.3 Generate answers with citations

Require the LLM to provide a citation for every factual claim.

Citations must refer to source chunk IDs.

#### 4.4 Validate citations

Implement a citation validation step.

For every citation:
- Check that the chunk ID exists in the retrieved context.
- Reject citations that do not resolve to a retrieved chunk.
- Reject or regenerate answers containing invalid citations.

The objective is to prevent the model from inventing sources or attributing claims to passages that were never retrieved.

**Phase 4 deliverable:** A grounded answer-generation pipeline that merges graph and vector evidence and validates every citation against retrieved chunk IDs.

---

### Phase 5 — Benchmark Against Plain Vector RAG

**Objective:** Demonstrate whether the hybrid graph and vector approach provides measurable improvements over a vector-only baseline.

This phase turns the project from a working technical implementation into an evidence-based engineering portfolio project.

#### 5.1 Build an evaluation dataset

Create a question set containing 50–100 questions.

Stratify the questions by difficulty:

| Question category | What it evaluates |
|---|---|
| Single-hop | Retrieval of a direct fact |
| Two-hop | Following two connected relationships |
| Three-hop | Following longer relationship chains |
| Aggregation | Combining information across multiple relationships |
| Out of scope | Correctly refusing questions the corpus cannot answer |

#### 5.2 Compare both systems

Run the same questions against:

1. The hybrid GraphRAG system.
2. A vector-only RAG baseline.

Use the same evaluation questions and comparable answer-quality criteria.

#### 5.3 Measure performance

Report:

- Answer accuracy by hop count.
- Overall answer accuracy.
- Latency per query.
- Cost per query.
- One-time graph ingestion cost.

The expected result is approximately comparable performance on single-hop questions, with an increasing advantage for GraphRAG as questions require more relationship hops.

This is an expected hypothesis, not a guaranteed result. The benchmark must establish whether the improvement actually occurs.

#### 5.4 Publish the results

The benchmark table is the primary portfolio artifact.

Place it at the top of the README, above the architecture diagram.

The README should make it easy to understand:
- What was built.
- How the architecture works.
- How GraphRAG differs from vector-only RAG.
- What the benchmark demonstrates.
- What additional cost and latency the graph introduces.

**Phase 5 deliverable:** A reproducible benchmark comparing hybrid GraphRAG against vector-only RAG, with results broken down by question complexity.

---

## 5. Definition of Done

The project is complete when both of the following conditions are satisfied.

### Functional requirement

A FastAPI endpoint can answer questions using the hybrid retrieval system and return validated citations.

### Evaluation and documentation requirement

The README opens with a benchmark table comparing the hybrid system against a vector-only baseline, with accuracy reported by hop count.

A functioning API alone is not sufficient. The benchmark is essential to demonstrating that the additional graph architecture provides measurable value.

---

## 6. Portfolio Outcome

The project should demonstrate the ability to design, implement, and evaluate a hybrid retrieval architecture for enterprise data.

The intended résumé statement is:

> Built a hybrid knowledge graph and vector RAG system over N documents; raised multi-hop question accuracy from X% to Y% against a vector baseline at Z ms p95.

The placeholders must be replaced with actual measured results. They must never be presented as achieved metrics before benchmarking.

---

## 7. Common Failure Modes

The project should explicitly address the following engineering risks.

| Failure mode | Why it causes problems | Required mitigation |
|---|---|---|
| Unrestricted ontology | Produces inconsistent entities and relationships that are difficult to query | Define a constrained ontology before extraction |
| Missing entity resolution | Creates duplicate nodes for the same real-world entity | Normalize names, compare similarity, and maintain aliases |
| Arbitrary LLM-generated Cypher | Creates security risks and unpredictable queries | Use predefined parameterized Cypher templates |
| Unsuitable document corpus | Provides insufficient meaningful relationships for graph retrieval | Select documents with real entity and relationship structure |
| Missing provenance | Makes graph facts difficult to trace back to evidence | Attach source chunk IDs to relationships |
| Non-idempotent ingestion | Repeated ingestion can create duplicate graph records | Use `MERGE` and document-hash caching |
| Unmeasured vector retrieval | Makes it difficult to distinguish routing problems from retrieval problems | Evaluate Recall@k before building the router |
| Unvalidated citations | Allows unsupported or invented source references | Validate every citation against retrieved chunk IDs |
| No comparative benchmark | Makes it impossible to demonstrate the value of GraphRAG | Evaluate against a vector-only baseline |

---

## 8. Stretch Goals

Once the core system is working and benchmarked, consider three extensions.

### 8.1 Incremental graph updates

Implement incremental updates instead of requiring full document reingestion whenever the corpus changes.

### 8.2 Community detection

Use community detection to identify clusters of related entities and support corpus-level summaries.

### 8.3 Graph visualization

Add a graph visualization to the response UI so users can inspect the relationships and paths supporting an answer.

These are extensions, not requirements for the initial definition of done.

---

## 9. Project Success Criteria

The project should ultimately demonstrate five capabilities:

1. **Knowledge extraction:** Convert unstructured documents into a structured graph with controlled entity and relationship types.
2. **Reliable persistence:** Maintain consistent entity identities, idempotent ingestion, and source provenance.
3. **Hybrid retrieval:** Combine graph traversal and semantic vector search according to question complexity.
4. **Grounded generation:** Produce answers supported by retrieved evidence and validated citations.
5. **Measured improvement:** Demonstrate the strengths and costs of GraphRAG through a reproducible comparison against vector-only RAG.

The ultimate objective is not simply to build another RAG application. It is to understand, engineer, and demonstrate why and when combining knowledge graphs with vector retrieval produces better answers than embeddings alone.
