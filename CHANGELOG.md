# Changelog

All notable changes to KRIOS are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
follows [Semantic Versioning](https://semver.org).

## [Unreleased]

### Documentation

- Added a prominent cost callout in the README and a short mirror in the
  runbook: live runs require funded Anthropic and xAI API accounts,
  separate from consumer subscriptions, with observed run costs and the
  shipped `per_run_cost_ceiling_usd` of 5.0.
- Harmonized the README with recent editorial revisions: expanded the
  KRIOS full-name intro, split the KRIOS and Shuriken name notes, moved
  the cost warning into Setup as a Warning alert with live-004 and
  live-005 costs, and noted the capstone context.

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
