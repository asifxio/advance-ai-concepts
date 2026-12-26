# Documentation maintenance protocol

This protocol is a new migration safeguard, requested in principle by the learner. Apply with AGENTS.md.

## Triggers and destinations
| Trigger | Required updates | Minimum content |
|---|---|---|
| Lesson finished, paused or topic switched | LEARNING_LOG, HANDOFF, CURRENT_STATUS learning pointer | Number/title, subtopic, actual concepts, examples/exercises and results, understanding evidence, unanswered questions, exact next lesson/subtopic |
| Code or configuration change | IMPLEMENTATION_LOG, CURRENT_STATUS; ARCHITECTURE if affected | Files/symbols, diff or commit if known, reason, behavior, pending tests, next action |
| Test, experiment, benchmark, bug investigation | IMPLEMENTATION_LOG, CURRENT_STATUS; LEARNING_LOG if learning occurred | Commands, actual results, expected vs actual, failures, metrics, environment, next diagnostic step |
| Design decision | DECISIONS; ARCHITECTURE/ROADMAP as applicable | Status, date, alternatives, rationale, trade-offs, approval evidence, validation plan |
| Milestone or blocker changes | ROADMAP, CURRENT_STATUS, HANDOFF | Dependencies, completed evidence, outstanding work, next action |
| Curriculum or teaching preference changes | LEARNING_PATH or LEARNING_FIRST_AGREEMENT; AGENTS if rules change | Confirmed change, rationale, original lesson numbering preserved |
| Scope or requirements change | PROJECT_OVERVIEW, ROADMAP; DECISIONS if applicable | Explicitly agreed change and acceptance criteria |
| New terminology | GLOSSARY | Definition, source, lesson reference if known; no mastery inference |
| End of substantial session / migration | HANDOFF and all affected files | Both resume points, open questions, blockers, latest evidence, pending documentation |

## Procedure
1. Capture evidence as work happens, not only after a long session. Do not depend on conversational memory.
2. Record facts with source (learner statement, transcript, file/symbol, command result, commit). Label inferred/proposed items separately.
3. Append historical records; correct stale current summaries without erasing history. Mark corrections and superseded decisions.
4. Keep a concise current snapshot at the top of HANDOFF, CURRENT_STATUS, ROADMAP, and ARCHITECTURE. Use HANDOFF as the session entry point, LEARNING_LOG as the canonical learning history, CURRENT_STATUS as the canonical implementation summary, ROADMAP for future work, and ARCHITECTURE for actual vs target. Logs retain detailed evidence. Avoid repeating full checkpoints across files; link to the canonical record.
5. Verify file writes and links. Report changed files and anything that could not be updated. If no access, provide a patch for user to apply.

When repository evidence contradicts an older document, first identify the dated checkpoint and current source/configuration. Correct the current summary and add a short supersession note where useful; do not rewrite history as if the newer state had always existed. Do not treat prose, dependencies alone, or a proposed architecture as proof of implemented/runtime behavior.

## Status meanings
Learning: not recovered / introduced / studied / practiced / independently demonstrated; record confidence separately. Do not infer completion of earlier lessons from numbering alone. Implementation: unknown / planned / in progress / implemented (inspected code) / tested (actual execution) / verified (acceptance criteria met) / blocked. A failing test is still an executed test, not verified behavior.

## Evidence priority
For implementation, inspect actual source, configuration, Git and tests; use runtime evidence to establish behavior. For learning, use learner statements, original lesson transcripts, learner explanations and exercises. For decisions, use explicit acceptance/rejection evidence; repository choices alone may establish what is used but not why it was chosen.

Never downgrade unknown historical progress to not started or replace it with a generic curriculum. Do not claim a migration is lossless until missing source conversations and repository evidence have been recovered or the learner acknowledges the gaps.
