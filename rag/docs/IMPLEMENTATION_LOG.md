# Implementation log

## Phase 3 vector path — 2026-12-31

Task 3 added `retrieve_question_passages` and six offline test cases. The full suite passed 36 tests. A read-only PostgreSQL check with the saved vector for chunk_03e1a40588f03235d6eb matched the exact top five. Automatic approval review blocked sending the evaluation question to Google for live embedding. The assistant made no external call. The learner subsequently ran `uv run python -m evaluation.live_embedding_check` for the Pydantic trusted-data question and reported the same five IDs in the same order for HNSW and exact search. Both labeled chunks appeared at ranks 1 and 3.

## Phase 3 classifier verified offline — 2026-12-31

Added `src/rag/routing.py` and `tests/test_routing.py`. The validated classifier returns graph, vector, or hybrid with optional bounded graph inputs and distinct reasons for intentional selection, abstention, invalid output, and provider failure. `uv run --no-cache --offline --no-sync --locked python -m pytest tests/test_routing.py` passed all 26 tests. The full suite with the same options passed all 30 tests with 18 dependency warnings. The ordinary `uv run` command could not write its interpreter cache in this environment. A separate offline check used the installed LangChain Google GenAI adapter with simulated generation and confirmed that valid JSON parsed and malformed output became `invalid_output`. Live model calls and database dispatch are pending. Next is the vector path in Task 3 after Task 2 review and commit.

## Phase 3 routing seed verified offline — 2026-12-31

Added `evaluation/routing_seed.json` with three calibration and 11 held-out questions. An inline check using `.venv/Scripts/python.exe` parsed the JSON and verified distinct question IDs and text, split and route counts, nine saved relationship IDs and their direction, and 14 referenced chunk IDs. It checked the source quotes, the two-edge aggregation, the two namespaced `BaseModel` candidates, the absence of `PROVIDES` edges, and shared chunk IDs in both held-out hybrid cases. The first run identified an incorrect `Pets` relationship ID. The full check passed after correcting it. No model or database calls were made. Next is the classifier contract and offline fallback checks.

## Reusable application HNSW retrieval

Added `retrieve_hnsw` in `src/rag/vector_retrieval.py`. It validates the query vector and search settings, returns typed passage records, and rolls back its local planner settings when the read finishes. The evaluation runner shares the planner configuration while retaining the benchmarks and metrics in `evaluation/`. A live read using a saved embedding confirmed the HNSW plan, top-three order, passage metadata, and settings isolation inside an existing transaction. Four existing tests passed.

## Application and evaluation layout reorganized

Moved exact and HNSW evaluation and the seed labels into `evaluation/`. Reusable corpus, vector storage, graph/vector retrieval, and the loader command now live in `src/rag/`. Moved graph and vector demos into `examples/` and removed the old `scripts/` wrappers at the learner's request. The four existing tests passed. Live PostgreSQL checks verified the relocated HNSW plan check, loader preview for 84 reusable rows, and vector retrieval. The local Neo4j port refused a connection during verification, so graph query delegation and the demo's empty result path were checked offline.

## Phase 2 acceptance

Compared all 84 PostgreSQL rows with the saved source passages and resolved entity lists. All 53 evidence references in the resolved graph pointed to a stored chunk ID. The benchmark shared one query embedding across search modes and measured five warm SQL round trips per question per mode, excluding Gemini and EXPLAIN. Median latency in milliseconds was 1.631 exact, 1.452 at ef_search 10, 1.304 at 20, and 1.266 at 40. HNSW matched every exact top-five ranking at all three settings. Mean label Recall@1/@3/@5 was 0.833/0.917/1.000. Four existing tests passed.

## Phase 2 HNSW plan fix and live comparison

The learner created the cosine index, but the original planner settings allowed a fallback plan. The runner now discourages bitmap scans and explicit sorts for the HNSW transaction, prints the fallback plan steps on failure, and offers `--check-plan` without provider calls. Both the live plan check and the full comparison passed at ef_search 10, 20, and 40. On all six questions, each setting returned the same ordered top five as exact search. Mean label recall was 0.833, 0.917, and 1.000 at cutoffs 1, 3, and 5, with exact overlap of 1.000 throughout. Four existing tests passed and offline checks exercised the plan-only and fallback diagnostic paths.

## Phase 2 HNSW comparison prepared

Added `scripts/compare_hnsw.py` with a separate index creation command and a comparison at ef_search 10, 20, and 40. Both retrieval paths reuse the same query embedding for each question. EXPLAIN guards against recording a fallback scan as HNSW. Four existing tests passed. Offline checks verified the plan guard, query vector reuse, and separate label recall and exact overlap calculations. Live index creation and evaluation are pending.

## Phase 2 exact retrieval scores reported by learner

The learner reported mean Recall@1 = 0.833, Recall@3 = 0.917, and Recall@5 = 1.000 for the six seed questions. These are aggregate scores against the seed labels for the 84 chunk corpus. Per-question ranks and latency were not provided. HNSW comparison remains pending.

## Phase 2 exact retrieval baseline prepared

Added six manually labeled seed questions across the three source documents and an evaluator that scores exact cosine retrieval at k = 1, 3, and 5. The query computes distances for the saved corpus before sorting. Offline checks confirmed all labels resolve to corpus IDs, verified the scoring arithmetic, and checked query parameters. The four existing tests passed. The live evaluator has not run.

## Phase 2 corpus load verified by learner

The learner ran the preview and apply commands against local PostgreSQL. Preview found 84 corpus chunks, two reusable rows, and 82 missing rows. Apply committed 82 new rows and the loader confirmed all 84 corpus chunk IDs have `gemini-embedding-001` embeddings. Next, establish exact retrieval scores on questions labeled before running the benchmark.

## Phase 2 corpus loader

Added `scripts/load_vector_corpus.py` and moved the shared PostgreSQL write logic into `src/vector_index.py` for the loader and the two passage exercise. Preview checks existing chunk IDs and model names. Apply embeds only missing passages and commits each batch separately. Four existing tests passed. An offline run with the real corpus files and fake database and embedder verified 84 chunks, two reused, 82 generated and inserted, and zero embedding calls on replay. The live preview timed out connecting to localhost PostgreSQL. Live bulk ingestion remains pending.

## Phase 2 two passage ranking verified by learner

The learner ran the PostgreSQL ranking exercise. The Pydantic question ranked the Pydantic passage first (cosine distance 0.2835 versus 0.4749). The FastAPI question ranked the FastAPI passage first (0.2134 versus 0.4525). Both matched the expected order. This verifies the reported two passage exercise. Corpus Recall@k and HNSW comparison remain pending.

## Phase 2 two passage retrieval exercise

Updated `scripts/inspect_embedding.py` to reuse existing trial embeddings, insert missing sample passages, and rank the Pydantic and FastAPI passages for two questions using PostgreSQL cosine distance. Existing pytest suite passed (4 tests). Offline checks exercised the missing sample insert, replay without a passage embedding call, and ranking parameters. Live provider and PostgreSQL results are pending.

## Phase 2 first chunk insert and readback

The learner confirmed `chunk_embeddings` was empty in `rag`, then reported reading back `chunk_386246ac5358b86f793f` with index 26, date 2024-04-01, 1708 characters, five entity IDs, 768 dimensions, and model `gemini-embedding-001`. The later passage export showed the expected Pydantic section and matched all five canonical entity IDs. Vector ranking remains pending.

## Phase 2 chunk table creation reported by learner

The learner reported running the agreed `CREATE TABLE chunk_embeddings` in `rag`. The table uses the original `chunk_id` as its primary key and stores chunk metadata, entity IDs, passage text, a `vector(768)` embedding, and its model name. The catalog and row count have not been independently checked. Next, inspect the schema and insert one real chunk.

## PostgreSQL pgvector activation verified - 2026-12-26

Learner reported running `CREATE EXTENSION IF NOT EXISTS vector` in DBeaver. `CREATE EXTENSION` reported zero updated rows; a subsequent `vector(3)` cast returned `[1,2,3]`, and a query returned database `rag`, extension `vector`, version `1.0.0`. This is learner-provided runtime evidence that the extension is installed and the type works in `rag`. No application schema, table, or code was created. Next: design the table contract; learner prefers storing original chunk content beside its embedding.

## PostgreSQL connectivity and pgvector availability - 2026-12-17

After the learner reported completing DBeaver setup, a read-only psycopg query returned `('rag', 'vector', '1.0.0', None)` from `pg_available_extensions`. This confirms PostgreSQL connectivity and that the `vector` extension is available for activation in `rag`. Next: learner enables the extension and checks that SQL accepts the `vector` type.

## PostgreSQL Compose setup and DBeaver installation attempt - 2026-12-17

Learner reported completing Docker setup. Inspected `docker-compose.yml` and confirmed the `postgres` service uses `pgvector/pgvector:1.0.0-pg16`, exposes localhost port 5432, and uses the `postgres_data` volume. The session could not launch WinGet, and the official installer download failed DNS resolution. A credentialed read-only PostgreSQL connection timed out. Next: install and connect from Windows, then check extension availability.

## Live cosine probe and PostgreSQL preflight - 2026-12-13

Learner ran `uv run python -m scripts.inspect_embedding` and reported cosine similarity 0.7165 for the Pydantic question and 0.4550 for the sourdough question. The rerun printed the same chunk ID and dimension with slightly different preview values. Docker Compose v2.39.2-desktop.1 parsed the proposed service and volume via `config --services` and `config --volumes` using a placeholder password. `docker info` was denied access to the Docker Desktop Linux engine pipe. PostgreSQL startup and database queries remain unverified. No source or Compose edits made by the mentor.

## First live passage embedding verified by learner - 2026-12-13

Learner reported `chunk_386246ac5358b86f793f`, 1708 passage characters, dimension 768, and preview values `[-0.015890105, -0.0022831408, 0.015038715, -0.050235104, 0.0023763515]`. Inspected the learner's `scripts/inspect_embedding.py`, which reads the original JSONL and requests `gemini-embedding-001` with `RETRIEVAL_DOCUMENT`. Next: compare one related and one unrelated query with cosine similarity. No additional mentor API calls or source edits.

## Phase 2 sample embedding probe - 2026-12-13

Verified the one-passage Python exercise with the repository virtual environment and a stubbed `embed_documents` method. It found the expected 1708-character passage and passed the full text, `RETRIEVAL_DOCUMENT`, and `output_dimensionality=768` to the client method. It printed the expected ID and the 768-element stub result. This check made no API call or database write. Live provider output is pending.

## Phase 2 learner provenance lookup - 2026-12-13

Learner reproduced the read-only PowerShell lookup of relationship `rel_6a91069b408750b735e1ddd8` in the saved corpus and its evidence in the original JSONL. Reported matching IDs (`chunk_386246ac5358b86f793f`), exact quote membership (`True`), and a saved passage length of 1708 characters. This verifies file-level provenance for the sample. Vector retrieval and cross-store validation remain pending.

## Phase 2 repository preflight - 2026-12-13

- `docker-compose.yml` declares only Neo4j. `pyproject.toml` declares `psycopg[binary]` and `pgvector`. Source, script and test inspection found no vector ingestion or retrieval implementation.
- A read-only PowerShell JSONL check found 57, 16 and 11 chunks in the three files, with 84 unique IDs. Reading `data/resolved/corpus.json` and the matching chunk file found the exact evidence quote for `Pydantic USES pydantic-core` in `chunk_386246ac5358b86f793f`, a passage with `char_count` 1708.
- No source changes, database calls or embedding requests during this check. Next: review the learner's provenance lookup, then verify the dimension of a real sample embedding.

## Reproducible Phase 1 acceptance summary - 2026-12-13

- **Extraction:** Three original chunk JSONL files contained 84 records. Extraction produced 83 valid records and one rejected record with a quote that differed from the source Markdown.
- **Resolution:** One resolver across the three extraction JSONL files generated `data/resolved/corpus.json`. It reduced 182 entity mentions to 80 entities and retained 37 typed edges with 53 quotes.
- **Persistence:** The learner ran `uv run python -m scripts.import_sample_graph --input data/resolved/corpus.json` twice. Observed creations were 77 entities, 37 relationships, and 53 evidence nodes on the first run, then 0, 0, and 0 on replay. The database already contained sample data.
- **Read-only verification:** Queried corpus IDs, compared typed edges and evidence properties against the JSON, and checked all 53 quotes against their original chunk text after whitespace normalization. These counts describe the corpus by ID. Database-wide counts were outside this check.
- **Next:** Phase 2 vector index and retrieval baseline. Benchmark results are pending.

## Phase 1 core acceptance - 2026-12-13

Learner posted the corpus import and replay: replay processed 80 entities and 37 relationships and created zero entities, relationships or evidence. Mentor read-only checks matched all 80 corpus entity IDs, 37 typed relationships and endpoints, and 53 evidence records in Neo4j, and verified every stored quote against the original identified chunk using validator whitespace rules. Core Phase 1 deliverable verified with deterministic resolution. One invalid extraction was excluded; embedding-based matching and namespace refinement remain deferred. Phase 2 starts with embedding the original chunks while preserving their IDs.

## Phase 1 corpus resolution - 2026-12-13

Verified matching chunk coverage across all three extraction files and resolved the valid records into data/resolved/corpus.json. Output contains 80 entities, 37 relationships and 53 evidence items. Next: import into Neo4j, replay, and check provenance. No model calls or database writes.

## Phase 1 first full document extracted - 2026-12-13

Learner posted live batched run for doc_7a3038a8184f6c10: 57 processed, 56 valid, one invalid, zero failed or unprocessed. Saved JSONL confirms the invalid chunk was rejected for an unsupported model_dump_json quote. Other two documents each have one valid sample record. Next: finish their extraction, then resolve only valid records and report the exclusion. No agent model calls or database writes.

## Phase 1 batched extraction - 2026-12-12

Updated models/prompts wiring in src/extraction/entity_extractor.py and model_factory.py and grouped cache-aware execution in run_extraction.py. Fake-chain checks passed for grouped requests, out-of-order results, missing-result feedback retry, 429 checkpoint, resume and fully cached replay. Existing pytest suite: 4 passed, 18 warnings. No live model calls during verification.

## Phase 1 extraction cost sample - 2026-12-12

Learner supplied one valid extraction from the third document and callback usage of 1,718 input and 328 output tokens on Gemini 3.5 Flash-Lite. Google Gemini Developer API Standard paid prices verified at $0.30 input and $2.50 output per 1M tokens (https://ai.google.dev/gemini-api/docs/pricing). Read-only cache audit: 2 matching entries for 84 chunks. One-sample projection for remaining calls is USD 0.1095, before variation and retries. Next: learner runs full extraction and checks counters before combined resolution and Neo4j replay. No agent model calls.

## Phase 1 live cache and cross-document checkpoint - 2026-12-12

Learner confirmed the repeated one-chunk extraction for a second document was a cache hit with no model call. Offline resolution of the saved extraction inputs to a temporary output yielded 5 entities, 1 relationships, and 1 evidence items. Next: capture input/output token usage on a representative small sample and estimate full extraction cost before bulk ingestion. No additional model calls or Neo4j writes performed in this check.

## Phase 1 multi-file resolution - 2026-12-12

Updated src/extraction/run_resolution.py with multi-value --input and optional --output. Ran the CLI twice via the project venv with temporary outputs. Single-file output matched the saved graph; replay across two files doubled processed records from 2 to 4 yet produced identical entities, edge and evidence. git diff --check passed. No model or Neo4j calls.

## Phase 1 extraction cache verified offline - 2026-12-12

Learner implemented and wired extract_with_cache and stated understanding. Temporary-directory fake-extractor checks verified a cache hit on replay, fresh extraction for changed document hash or model, and no caching of invalid results. No paid calls made. Next Phase 1 exercise: run corpus-wide resolution on saved extraction JSONL files with one shared EntityResolver while preparing a representative cost sample before full extraction.

## Phase 1 validation retry verified offline - 2026-12-12

Learner added extract_with_validation_retry and wired it into the runner. Mock checks passed for valid, invalid-then-valid, and invalid-twice paths and verified call counts. The retry repeats the same prompt; feedback is a proposed improvement. Next learner task: reuse valid chunk results using a versioned cache key that reflects the document and extraction inputs. No paid calls made.

## Phase 1 graph importer - 2026-12-12

Completed scripts/import_sample_graph.py with optional --input, batched writes, dynamic validated edge types and evidence, and one transaction per graph. Two live sample runs via the project venv processed 4 entities and 1 edge each and created zero nodes, edges or evidence. A synthetic rollback-only exercise wrote PROVIDES and USES, replayed both without duplicates, then verified exercise data was absent after rollback.

## Phase 1 completion target - 2026-12-12

Learner wants to finish Phase 1 today through the build-along. Verified 84 saved chunks across three documents and two saved extraction records from one document. Read-only Neo4j query found four Entity nodes and one Evidence node. EXPLAIN verified support for parameterized relationship types. Current importer selects only the first edge and hardcodes PROVIDES. Next learner exercise: import every resolved edge with its declared type and verify replay. Remaining Phase 1 gates include multi-document resolution and persistence, extraction retry/cache/cost checks, and end-to-end acceptance. No source changes or live extraction in this checkpoint.

## Lesson 6 Python graph retrieval verified by learner - 2026-12-12

Learner ran uv run python -m scripts.read_graph_evidence with Pydantic and posted the PROVIDES validation fact, a supporting quote, and chunk_13b0edab28c506932b42. This verifies the sample Python retrieval path for one known entity. Next exercise: render a deterministic cited answer and verify the existing empty-result path with an unknown entity before introducing LLM generation. No source edits in this turn.

## Lesson 6 script organization - 2026-12-12

Moved write_one_entity.py to scripts/import_sample_graph.py. SHA-256 verified identical content. Project virtual environment resolved the module/imports and compiled the script. No live database import performed for this move.

## Lesson 6 live Neo4j exercise - 2026-12-12

Used project venv and Neo4j driver to verify local Bolt connectivity, then ran parameterized MERGE queries with isolated practice labels and random IDs inside an explicit transaction. First write (1 edge, 1 evidence), replay (1, 1), second chunk (1, 2). Explicit rollback verified by a separate read: 0 practice entities, edges or evidence. Used illustrative IDs based on the run and chunk, and one fixed quote. No uniqueness constraints or failure injection exercised. No committed database writes or project source edits.

## Neo4j exercise preflight - 2026-12-12

Ran docker compose ps -a neo4j. The Docker Desktop Linux engine pipe returned access denied. TCP port 7687 accepted a connection. Neo4j authentication was not verified. Container state remains unknown. No database write or persistence test was performed. Resume by establishing access to the local Neo4j instance, then run the sample import and replay exercise.

## 2026-12-10 — Read-only repository recovery and existing-test execution

No source/configuration/test/data modifications; documentation only. Inspected all source and tests plus pre-existing uncommitted changes. Git HEAD e2fc286; Git root is parent of rag/. Recovered ingestion, extraction and deterministic per-file resolution; no database or retrieval integration found. Full inventory/environment/limitations: MIGRATION_AUDIT.md, repository recovery section.

Executed `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`: expected existing unit suite to run; actual **4 passed, 18 warnings in 0.39s**, exit 0 (Python 3.14.7, pytest 9.2.0). Warning details in audit. Additional inline Python parsed artifacts, counted 84 chunks, checked two valid extraction records against source quotes/references and reproduced saved 4-entity/1-edge graph in memory. No model/API/database/network calls or data rewrites.

Remaining: corpus-wide resolution, namespace ownership, ontology prompt/schema mismatch, validation/cache/budget gaps, Neo4j design/writer and later RAG stages. These are inspection findings, not new implementation milestones. Next: establish learner's exact Lesson 6 stopping point before teaching/design/code. Source changes require explicit approval.

## Historical project implementation
Actual change history, Git references, commands and tests were not supplied in the migration evidence. No project implementation entries can be verified here yet. This does not mean no code was written. Recover from repository/Git, original discussions and learner statements, distinguishing source presence from tested behavior.

## Current engineering checkpoint
Unknown: last file changed, latest working command, unresolved bug and next implementation task. Recover these through read-only inspection; record them in CURRENT_STATUS and HANDOFF.

## Update after every meaningful implementation change, test or debugging session
Append dated entry: phase/component; goal; files inspected and changed (exact symbols); decision reference; implementation summary; actual commands; expected behavior; actual outputs/errors and metrics; test status; environment/version; limitations; next step; commit if known. Record failed tests and unresolved issues too. If no test ran, say so. Update CURRENT_STATUS and ARCHITECTURE as applicable; record learner understanding separately in LEARNING_LOG.

Migration packaging activity belongs in MIGRATION_AUDIT, not as a fabricated engineering milestone.
