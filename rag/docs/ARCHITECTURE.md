# Architecture

## Phase 3 vector path — 2026-12-31

The vector entry point is `retrieve_question_passages` in `src/rag/vector_retrieval.py`. It embeds a question with the stored model and query task type, then delegates to `retrieve_hnsw`. An injected embedder supports offline checks.

## Current actual architecture · 2026-12-31

| Stage | Entry point or artifact | Output |
|---|---|---|
| Chunking | `data/chunks/doc_*.jsonl` | 84 chunks across three documents, each with a stable chunk ID |
| Extraction | `src.extraction.run_extraction` | One JSONL per document in `data/extractions/`. Up to six uncached chunks per request by default. Per-chunk validation, cache, and one grouped validation retry |
| Resolution | `src.extraction.run_resolution` | One shared deterministic resolver combines the valid records into `data/resolved/corpus.json` |
| Persistence | `src/graph_insertion/graph_insertion.py` (`write_graph`, `main`) | Loads a `ResolvedGraph`; writes entity nodes, typed relationships, and evidence nodes in one Neo4j transaction |
| Graph lookup | `src/rag/graph_retrieval.py`, demonstrated by `examples/read_graph_evidence.py` | Parameterized read query for outgoing `PROVIDES` edges and source quotes |
| Embedding experiment | `examples/inspect_embedding.py` | Inserts either missing sample passage and ranks the two stored passages for two questions |
| Vector corpus loader | `src/rag/load_vector_corpus.py`, `src/rag/corpus.py`, `src/rag/vector_index.py` | Combines saved chunks, document dates, and graph entity IDs. The learner confirmed a corpus load of 84 rows with two rows reused and 82 inserted |
| Vector retrieval | `src/rag/vector_retrieval.py` | `retrieve_hnsw` accepts a query embedding and returns up to k passages with text, document and graph identifiers, and cosine distance. The embedding demo still uses the selected passage lookup |
| PostgreSQL | `docker-compose.yml` and `chunk_embeddings` | PostgreSQL 16 with pgvector 1.0.0 stores the 84 corpus passage vectors and their metadata |
| Retrieval evaluation | `evaluation/` | Exact cosine baseline, HNSW comparison, and six questions with labeled chunk IDs |
| Route classification | `src/rag/routing.py` | Binds a configured chat model to the few-shot prompt and returns a validated route, reason, and optional graph request. Verified offline |

Phase 1 verified the graph against Neo4j and the source chunks. Phase 2 verified the vector path and shared chunk IDs. Examples and evaluation import reusable application modules from `src/rag/`. Benchmark scoring and query plan controls stay in `evaluation/`. Phase 3 classification is available offline. Retrieval dispatch, live routing evaluation, grounded answers, and the API are pending.

## Phase 1 batched extraction - 2026-12-12

Extraction CLI groups uncached chunks from one document in one structured invocation, matches results by chunk ID and validates every result against its original text. Existing per-chunk JSONL and cache formats remain compatible.

## Phase 1 multi-file resolution - 2026-12-12

run_resolution.main now accepts one or more extraction JSONL files, applies one in-memory EntityResolver across all inputs, and writes one ResolvedGraph JSON. Default output retains the input stem for one file and uses corpus.json for multiple files.

## Historical Phase 1 graph importer note - 2026-12-12

At that checkpoint the importer was described as `scripts/import_sample_graph.py`. The current source is `src/graph_insertion/graph_insertion.py`; use the current actual architecture table above for live paths.

## Historical inspected architecture — 2026-12-10

This section supersedes the historical unrecovered statement below; target remains separate.

| Stage | Exact source / contract | Current output |
|---|---|---|
| Fetch / parse / clean | fetcher.fetch_page; parser.parse_document; cleaner.clean_markdown | HTML -> Document dataclass with Markdown, metadata |
| Identity / chunk / disk | pipeline.ingest_url, canonicalize_url, generate_document_id; chunker.create_chunks | URL SHA-256 prefix doc ID (16 hex); content hash; chunk ID (20 hex) from document/path/content; data/raw, processed, chunks |
| Structured extraction | entity_extractor.create_extraction_chain / extract_chunk; model_factory; models.ExtractionResult; validator.validate_extraction | Chunk dict -> extraction entities/relationships + validation; runner adds status and document/chunk IDs to JSONL |
| Identity resolution | normalizer.normalize_name / generate_id; EntityResolver.process_record / get_graph | Valid records -> ResolvedGraph entities/relationships; IDs use SHA-256 prefix 24 hex; evidence retains chunk_id, document_id, quote, confidence |
| Resolution persistence | run_resolution.main | One file -> data/resolved/<input-stem>.json; in-memory registry per invocation |
| App entry | src/rag/__init__.py:main | Greeting only |

CLI entry modules: src.ingestion.run_ingestion (fixed FastAPI Dependencies URL), src.extraction.run_extraction (--chunks, --limit default 2), src.extraction.run_resolution (--input). Inspection did not execute these writing/network paths.

Current provider config: Google GenAI / gemini-3.5-flash-lite, configurable through model_factory; old artifact model unknown. Neo4j, pgvector/psycopg and FastAPI are installed but no database/API integration found. No cross-store shared IDs have been tested because neither store pipeline exists in inspected source. Detailed dependency versions, corpus and validation: MIGRATION_AUDIT.md.

Important boundaries: extraction validators check quotation membership, not semantic entailment; resolver skips non-valid records and self-loops after merge, aggregates directed edges and evidence, and derives identity from normalized mention name. Namespace source heuristic is imperfect; corpus-wide integration and database constraints are pending. A JSON graph is not Neo4j persistence.

## Historical migration architecture — not recovered at that time
No project code, schema, config, Git or runtime evidence was available at migration. Do not treat the diagram below as implemented. During repository inspection, populate a component map with exact files/symbols, dependencies/versions, input/output contracts, execution flow, persistence schemas, tests and differences from target.

## Target architecture from original brief
```text
Documents -> parse/chunk -> stable shared chunk IDs
   |-> extraction -> schema validation/retry -> entity resolution -> Neo4j
   |-> embeddings + metadata -> PostgreSQL/pgvector (HNSW)
Question -> router -> graph templates / vector search / both
   -> graph path verbalization + retrieved passages
   -> deduplication / labeled context -> answer generation
   -> citation validation -> FastAPI response
```

### Ingestion
Constrained domain ontology, validated extraction, cache by document hash and budget cost. Normalize/resolve aliases; canonical entities with alias lists. MERGE for repeatability and edge provenance. Stable chunk IDs connect both stores. Design issues to inspect: direction, temporal assertions, conflicting/multiple sources, stable identity, constraints and transaction behavior. MERGE alone does not ensure uniqueness in every design.

### Vector retrieval
Embed the same chunks; store original text, shared chunk ID, and metadata (document ID, section path, date, entity IDs) alongside the vector. Use pgvector/HNSW and measure recall at k and ef_search trade-off before router. Verify model/dimension, metric, index/filter behavior and embedding version. The accepted content-storage choice is a target design; its schema and update behavior remain pending.

### Routing and graph execution
Constrained few-shot enum router and low-confidence dual fallback. Resolve question entities; use reviewed Cypher templates with validated parameters, not arbitrary generated queries. Log decisions and outcome. Suggested safeguards: read-only privileges, query limits and timeouts.

### Fusion and answers
Convert paths to statements with provenance, merge/deduplicate passages, label sources, require claim citations and validate membership against actually retrieved chunk IDs. Reject/regenerate invalid citations under bounded retry (suggestion). Citation membership alone does not prove claim support; evaluate support separately (suggestion).

### API and evaluation
FastAPI endpoint; actual contract not recovered. Evaluate vector-only and hybrid under comparable settings, report accuracy by hop count/question type, latency, query and ingestion cost. Suggested metrics: citation support, router errors, retrieval recall and ablations.

## Maintenance
Whenever code changes system components, schemas, data flow, dependencies or contracts, update actual architecture with inspected evidence and note target deviations. Record rationale in DECISIONS. Never silently promote target design into actual architecture.
