# Changelog

All notable changes to KRIOS are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
follows [Semantic Versioning](https://semver.org).

## [Unreleased]

## [1.1.0] - 2026-11-27

Loop-recovery fixes, question-part coverage, and a branded HTML report.

### Added

- **Question-part coverage.** Code splits a question into parts and checks
  that each one is covered by a sub-question, a query, and a key claim. The
  Researcher is asked once more when a part is dropped. A plan that still
  misses a part is frozen with `uncovered_question_parts`, shown on the
  plan-approval card, `krios status`, and the report.
- **Replan on a scope edit.** `krios decide --choice edit --scope "..."`
  now replans (`plan_replanned`) and opens a new plan-approval card.
  `--edit-mode text` keeps the old text-only edit.
- **`krios resume`** reloads a run after a crash, catches `state.json` up to
  the event log and the store, and continues until the next blocking card.
- **`krios reextract`** retries only extractor calls that failed in the
  provider or the transport.
- **Identifier resolution.** A work with no resolving DOI can be admitted
  from an arXiv id, an ACL Anthology id, an OpenAlex id, or an
  OpenAlex/Crossref title-and-year lookup.
- **Reason codes.** `NO_TEXT` is a tenth reason code (a source with no
  extractable text, held for review). `extractor_call_failed` is logged for
  provider and transport errors.
- **Branded HTML report.** The self-contained HTML report embeds the KRIOS
  banner and Shuriken badge (light and dark), and "How to read this report"
  is now a Term / Meaning / How to use it table.

### Fixed

- A follow-up no longer reopens a contradiction the researcher already
  settled for the same claim and the same contradicting source. A new
  contradicting source still opens one card, and that card quotes the
  earlier decision.
- `krios decide` on a card that is already resolved returns a notice and
  writes no decision row and no `researcher_decision` event.
- State is saved before each model step and again if the call raises, so
  `state.json` does not fall behind the event log or the store.
- A source with no extractable text is fetched from OpenAlex and then
  Crossref before it is dropped. If there is still no text, it is pending
  `NO_TEXT` and held for review. It is not counted as `OFF_TOPIC`.
- Contradiction briefs now include both excerpts and the source metadata.
  The Critic is no longer told only that the two evidence ids conflict.

### Documentation

- Added a prominent cost callout in the README and a short mirror in the
  runbook: live runs require funded Anthropic and xAI API accounts,
  separate from consumer subscriptions, with observed run costs and the
  shipped `per_run_cost_ceiling_usd` of 5.0.
- Harmonized the README with recent editorial revisions: expanded the
  KRIOS full-name intro, split the KRIOS and Shuriken name notes, moved
  the cost warning into Setup as a Warning alert with live-004 and
  live-005 costs, and noted the capstone context.

- Documented `krios resume`, `krios reextract`, the scope-edit replan, and
  the question-coverage check in the README, design notes, runbook, and
  testing notes.

## [1.0.0] - 2026-11-27

First public release of KRIOS and its first component, Shuriken: an
evidence-governed multi-agent research system.

### Added

- Released under the [Apache License 2.0](LICENSE).

- **Governed multi-agent research.** Four agents (Researcher,
  Extractor-Evaluator, Critic, Synthesizer) run under a deterministic code
  controller. The LLM reasons; code governs.
- **Frozen, hashed plans with human approval.** No retrieval runs until the
  researcher approves the plan, and the approved plan is hashed.
- **Three-source sufficiency.** A key claim needs at least three independent,
  credible T1 or T2 sources and no unresolved contradiction.
- **Source tiers T1 to T3**, claim grades, nine reason codes, and append-only
  status changes in a SQLite provenance store, with deterministic replay.
- **Critic review** by a model from a different family, covering plans and
  drafts, with its verdicts always recorded.
- **Call logs.** `krios calls` prints a per-call model log (agent, model,
  tokens, cost, duration, outcome), with optional full prompts and responses.
  Logs are redacted as written and can be pruned with `krios prune-logs`.
- **Adapter availability.** A missing or unconfigured source adapter is
  reported and logged, and the run blocks rather than continuing silently.
  The OpenAlex address comes from `--openalex-mailto`, `OPENALEX_MAILTO`, or
  the policy file, and ships empty.
- **Relevance tuning.** A topical relevance check and extraction prefilter
  keep off-topic sources out, and follow-up queries cannot drift from the
  approved scope.
- **OpenAlex and Zotero retrieval**, with DOI deduplication and a Zotero
  search that matches on terms.
- **Reports with citations.** Markdown reports carry DOIs and links for every
  source and a References section, and an HTML report is more readable, with a
  summary card, a table of contents, and a sortable references table.
- **Optional follow-up envelope.** An opt-in policy lets the controller
  approve bounded follow-up rounds within the approved scope, with every
  automatic approval recorded. It is off by default.
- **`krios stop`** ends a run cleanly and records the decision.
- **Per-run budget** of estimated cost and active time, checked before every
  model call.
- A test suite of 202 tests that needs no network and no model, and a CI
  workflow that attaches test and coverage reports to each release.
