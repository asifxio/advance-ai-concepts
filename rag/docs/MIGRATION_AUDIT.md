# Migration audit and recovery ledger

> **Historical snapshot.** This audit describes repository evidence gathered on 2026-12-10 and must not be used as the current implementation inventory. Later dated entries and live source supersede its statements about missing graph persistence and source paths. Current state: [CURRENT_STATUS.md](CURRENT_STATUS.md); current source map: [ARCHITECTURE.md](ARCHITECTURE.md); resume point: [HANDOFF.md](HANDOFF.md). The original audit evidence below is retained as history.

## Repository recovery — 2026-12-10

This inspection supersedes the implementation unknowns in the historical migration snapshot below. It does not recover the original lesson transcripts or certify a lossless migration.

### Evidence and boundaries
- Project directory: `D:/AI projects/rag`; Git root: `D:/AI projects` (paths in commit objects have the `rag/` prefix).
- Git history: `588a812` (2026-11-27, start rag project), `e2fc286` (2026-12-04, entity extraction), current HEAD. `git show HEAD:rag/README.md` returns an empty committed README; the current migration guide is a working-tree addition to that file.
- Initial `git status --short`: modified README.md, pyproject.toml, src/extraction/models.py, src/extraction/validator.py, todos, uv.lock; untracked AGENTS.md, docs/, data/extractions/, data/resolved/, entity_resolver.py, normalizer.py, run_extraction.py, run_resolution.py and tests/test_entity_resolution.py. These are pre-existing changes, not changes made by this inspection. No commit, checkout, reset or source edit performed.
- Read AGENTS.md, all 14 Markdown files in docs/, original brief, all 19 Python source files, both test files, manifests/lockfile, todos and data artifacts. `scripts/` contains no files. Never read or printed API key values; only LLM_PROVIDER and LLM_MODEL configuration values were inspected.
- Workspace text-file inventory found no prior lesson transcript. Saved-file searches for Neo4j/Lesson and Enterprise Knowledge Graph returned unrelated results, not a matching transcript. Available conversation-context search returned no matching conversation. These searches do not prove the original conversations do not exist elsewhere.
- User reconfirmed Lesson 6 — Neo4j and Graph Persistence in this session. No new lesson was taught; titles/content of Lessons 1–5, exact Lesson 6 stopping point and Lesson 7 remain unrecovered.

### Recovered implementation
- Corpus: Pydantic Models (`doc_7a3038a8184f6c10`, 57 chunks), FastAPI Dependencies (`doc_96a1dcdf94e2ec17`, 16), FastAPI Request Body (`doc_a106cd5ebeea2961`, 11). Each has raw HTML, processed Markdown/metadata and JSONL chunks: 84 chunks total.
- Ingestion: HTTPX fetch -> custom BeautifulSoup article/main rendering (trafilatura fallback/metadata) -> Markdown cleanup -> deterministic URL/document and content hashes -> heading-aware, code-fence-aware character chunking -> disk artifacts. Sources: src/ingestion/*.py.
- Extraction: LangChain configurable chat model, temperature 0, provider retries 2, structured Pydantic JSON-schema output; custom validation checks IDs, canonical-name duplicates, references, nonempty source quotation and self-links. CLI processes two chunks by default; records valid/invalid/error and overwrites the document output file. No application validation retry, extraction cache or cost accounting found.
- Configuration selects google_genai / gemini-3.5-flash-lite, whereas original brief proposes Claude. This proves current configuration, not which model produced old artifacts or why it was chosen.
- Resolution: NFKC/whitespace normalization, type-specific aliases, case preservation for Class/Function/Module, deterministic type/namespace/name hashes; directed relation IDs, evidence aggregation and remapped endpoints. One resolver instance per CLI input file; JSON output, no database writer. Names come from normalizing entity.name, not the extracted canonical_name.
- Only saved extraction: two valid Pydantic records; saved graph: four entities, one PROVIDES edge. Schema and quotation checks rerun successfully; both chunk/document references match. In-memory resolution reproduces the saved graph exactly. This is a local sample check, not corpus-wide correctness or fresh LLM extraction.
- No Neo4j connection/writer, Cypher, constraints, vector schema/index/embedding retrieval, router, fusion, citations, API route or evaluation implementation found in the inspected source. src/rag/__init__.py is only a Hello-from-rag entry point. Installed dependencies do not prove these features exist. External database state/setup remains unknown; no connection attempted.

### Environment and actual validation
- Windows / PowerShell; project venv Python 3.14.7; .python-version 3.14; requires-python >=3.14; uv_build >=0.12.3,<0.13.0; pyvenv.cfg records uv 0.12.3.
- Installed direct dependencies inspected via importlib.metadata: beautifulsoup4 4.15.0; fastapi 0.165.0; httpx 0.28.1; langchain 1.5.2; langchain-google-genai 4.5.4; neo4j 6.4.1; pgvector 0.5.1; psycopg 3.3.9; pydantic 2.14.4; python-dotenv 1.2.4; trafilatura 2.4.0; uvicorn 0.54.0; pytest 9.2.0. pyproject uses lower bounds; uv.lock pins resolutions. No dependency installation/update performed.
- Command: `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` -> **4 passed, 18 warnings in 0.39s**, exit 0. Two ingestion tests cover article formatting and fence/heading handling; two resolution tests cover aliases and distinct namespaces.
- Warnings: 17 LangSmith asyncio.iscoroutinefunction deprecations, one urllib3 optional PySocks warning. No failing tests observed. Existing tests do not establish extraction, database persistence or full RAG acceptance criteria.
- Additional read-only Python checks parsed all JSON/JSONL artifacts, counted records, revalidated saved extraction evidence and reproduced resolution in memory. No network fetch, LLM call, ingestion output rewrite, DB operation or benchmark run.

### Outstanding problems and next evidence
1. Source namespace heuristic scopes Python dataclasses to pydantic in the saved graph; document source is not necessarily symbol ownership. Backlog already acknowledges this issue.
2. Corpus-wide resolution is not integrated; each CLI run starts a new registry. todos explicitly retains deterministic MVP and calls corpus-wide resolution necessary before multi-document Neo4j population; historical acceptance provenance is unavailable.
3. Schema includes BELONGS_TO, prompt does not. Type compatibility is requested by prompt but not enforced by custom validator; canonical-name duplicate validation casefolds software symbols despite resolver preserving their case. These are inspected inconsistencies/risks, not failing-test results.
4. Extraction reruns overwrite prior document JSONL, including default two-chunk runs; no resume/cache/validation-retry/budget mechanism found. Fresh provider behavior is untested.
5. Missing tests: relationship remapping/aggregation, invalid record handling, repeat processing, cross-document identity, validator failure modes, Neo4j persistence. No tests added during initial inspection.
6. Exact historical last task/error and Lesson 6 subtopic require original transcript or learner checkpoint. Suggested engineering discussion: inspect resolved graph contracts and corpus-wide resolution before designing the Neo4j boundary; this is a proposal, not a recovered lesson plan.

## Evidence available
- Verbatim original project brief, copied to sources/ORIGINAL_PROJECT_BRIEF.txt.
- Supplied ChatGPT workflow discussion (visible in migration conversation): persistent repository docs, learning-first mentoring, inspect before changing, theory/design before implementation, validate and document, session handoffs. Original discussion text is not copied into this package because the attachment was not present in the current filesystem.
- Learner's explicit latest lesson statement: Lesson 6 — Neo4j and Graph Persistence.
- Learner's explicit request: after each lesson update LEARNING_LOG with lesson number, concepts covered, practical exercises, understanding level and precise next starting point.
- Original 13 generated Markdown file contents in conversation. The old ZIP/files were not present in current filesystem, so audit is based on the original generated content, not a byte-for-byte inspection of any locally edited copies.
- Original custom instructions unavailable.

## Recovery ledger
| Missing item | Recovery source | Status |
|---|---|---|
| Lessons 1–5 titles, actual content and progress | Original lesson conversations / learner confirmation | Open |
| Lesson 6 exact subtopics, exercises, outputs, understanding and stopping point | Original Lesson 6 transcript / learner confirmation | Open |
| Next original lesson | Original curriculum / learner confirmation | Open |
| Actual repository, source stack, versions and implemented components | Local repository inspection | Open |
| Last engineering task, unresolved errors, tests and metrics | Git, logs, tests, previous conversations | Open |
| Accepted architecture choices and rationale | Original decision discussion and code | Open |
| Original custom instructions | Original export if available | Unavailable at migration; reconstructed rules provided |

Recovery rule: source facts with exact evidence, mark unknowns explicitly, merge without overwriting existing valid history. Do not mark recovery complete just because docs exist.

## Audit of original 13 files
| File | Correction in v2 |
|---|---|
| README | Adds current lesson and implementation evidence boundary; navigation |
| AGENTS | Mandatory update triggers and resume protocol |
| ARCHITECTURE | Separates target and actual |
| CURRENT_STATUS | Lesson pointer, granular implementation recovery inventory |
| DECISIONS | Separates brief requirements, proposals and accepted decisions |
| GLOSSARY | Labels reference-only material |
| HANDOFF | Exact known lesson checkpoint, recovery-first session |
| IMPLEMENTATION_LOG | No migration activity masquerading as engineering history |
| LEARNING_FIRST_AGREEMENT | Lesson maintenance, continuity and permission rules |
| LEARNING_LOG | Real confirmed Lesson 6 entry, no invented details |
| LEARNING_PATH | Separates original numbering from suggested topic map |
| PROJECT_OVERVIEW | Preserves original requirements, separates extra suggestions |
| ROADMAP | Resume points independent of phase, no reset |

New files: DOCUMENTATION_PROTOCOL and this audit. Source brief preserved verbatim. Layout is proposed root AGENTS + docs; do not replace existing README or docs blindly. Teaching and maintenance rules are reconstructed and expanded, not original custom instructions. No code/tests inspected or changed. Lossless migration cannot be certified until missing historical sources are recovered.
