# Decisions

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
