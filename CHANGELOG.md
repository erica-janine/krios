# Changelog

All notable changes to KRIOS are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
follows [Semantic Versioning](https://semver.org).

## [Unreleased]

### Documentation

- Renamed "official finding" to "passed release criteria" in the evaluation,
  the examples index, the design notes, the runbook, and the testing notes.
  The term described what the system established, not an external
  endorsement. Code identifiers and generated report text are unchanged.
- Stated in the README and `docs/evaluation.md` that High means the
  deterministic source-count rule was met, not that a claim is strongly
  supported.
- Added `docs/evaluation.md` (evaluation criteria, how the golden set is built,
  and the ten-run scorecard with expected and actual outcomes, grades, flags,
  and costs, $11.56 in total) with three charts under `docs/evaluation/`.
- Added nine sample reports under `examples/reports/` with an index in
  `examples/README.md`. The approver's name is replaced with "the researcher";
  the reports are otherwise unedited.
- Added a "Problem and who it's for" section to the README, and linked the
  evaluation and the examples from the README layout, roadmap, and
  documentation list.
- Added the MAESTRO threat mapping for v1.2.0
  (`docs/security/maestro-threat-mapping.md`, summary image
  `docs/security/maestro-summary.png`): 64 threats across the seven MAESTRO
  layers and cross-layer (30 Implemented, 28 Partial, 6 Gap), each traced to
  code and tests, with the remaining Partial and Gap items as a hardening
  roadmap. The README roadmap now links to it.
- Added `docs/jackline.md`, which defines the Jackline, the KRIOS platform
  governance discipline, and maps it to platform mechanisms. Linked from the
  README and the design notes.

## [1.2.0] - 2026-11-28

Governance fixes from the golden-set runs, a recorded contradiction decision
that keeps the claim contested, `human_edit` for failed drafts, and a
dark-by-default HTML report.

### Known limitations

- A claim whose only sources are T3 and below the credibility cutoff reads as
  zero independent sources and is not marked `TIER3_ONLY`, because that
  reason code counts admitted T3 sources only. The claim still grades Low and
  is flagged; only the explanation is missing.
- A run with no committed evidence (every source corroborative, below the
  cutoff) cannot synthesise a draft. It ends on a `draft_review_failed` card
  with no draft, so every option except `human_edit` stops the run with no
  report, instead of a clear "no usable evidence" report. It stops safely,
  without a finding.

### Added

- `NO_STANCE` reason code (the closed set is now eleven). Before synthesis,
  an admitted source whose every committed excerpt on the plan's claims is
  neutral stays admitted with its tier and is disclosed as `NO_STANCE`
  (`neutral_on_every_plan_claim`). It was previously excluded as `OFF_TOPIC`.
- `[loops] settled_contradictions` policy key (`qualify`, the default, or
  `card`). See Fixed.
- `[loops] decided_contradictions` policy key (`keep_contested`, the default,
  or `clear`). See Fixed.
- `tier_earned` column in the evidence store's `sources` table. Older store
  files gain it when they are opened.
- Plan-approval check for a direct answer. When no key claim answers the
  question (every claim is a side branch, or covers under 75% of the
  question's concepts), the card carries a `direct_answer_missing` warning
  and a `plan_check` event is logged. It flags and does not block.
- `human_edit` on a `draft_review_failed` card. The researcher passes a
  replacement draft (`krios decide --choice human_edit --draft-file draft.json`,
  or `--draft-text`), usually the held draft printed by the new
  `krios draft --run-dir RUN --out draft.json` and corrected by hand. It goes
  through the same `assess_draft` checks as a model draft. A passing draft is
  released flagged and labeled human-edited in the Markdown and HTML reports,
  `state.json` (`human_edited`), and a `human_edited_draft` event. A failing
  draft leaves the card open and logs `human_draft_rejected`.
- `end` on a `draft_review_failed` card: stop without a finding.
- `envelope_follow_up_rounds_run` in `krios status`, and `envelope_round` on
  each `follow_up` event. Older runs backfill the counter from the log.
- `krios calls --mismatches`, and `claim_mismatch` tracing when the per-call
  log is `full` (`--call-log full` or `[run_log].call_log = "full"`): the
  rejection event carries the redacted echoed and expected claim text, the
  first position where they differ, and context. The listing points at the
  matching `llm_calls/` detail files.
- `krios --version` prints the package version. The OpenAlex, Zotero, and
  identifier-resolution user agents are built from `krios.__version__`, so
  they no longer drift (the resolver still sent `0.0.1`).

### Changed

- The HTML report is dark by default, whatever the viewer's OS colour
  setting, with the dark KRIOS banner and Shuriken badge. A "Switch to light"
  button in the contents sidebar restores the light palette and light artwork.
  Print always uses the light palette. Markdown reports are unchanged.
- The `draft_review_failed` card's `edit` option is gone from new cards. It
  never edited text: it ended the run with no finding. That choice is now
  `end`. Cards opened before this change still accept `edit` with the same
  meaning, and the card text describes every option.
- `envelope_rounds` in `krios status` now says what it counts: plan revisions
  approved under the envelope. A run whose follow-ups stayed on the approved
  plan read `0/2` after two rounds, which looked like no rounds had run.

### Fixed

- Recording a decision on a `genuine_contradiction` card no longer clears the
  contest. The pair is still marked resolved, so the settled-contradiction
  policy does not reopen it, but the claim stays contested with the decision
  attached (`decision_recorded` on the grade, a claim-level
  `RESEARCHER_DECISION` from `contested` to `contested`) and cannot be High.
  The report's Findings read `Contested: yes, decision recorded`, and the HTML
  chip reads "Contested · decision recorded". A decided contest does not hold
  the run, and a decided claim that already has enough independent sources
  gets no follow-up round. `decided_contradictions = "clear"` keeps the
  earlier behavior.
- The report's Decisions list shows an identical repeated human decision
  (same text after whitespace folding, same claim) once. The store keeps
  every row.
- A budget halt mid-batch no longer discards extraction replies that were
  already paid for. Their evidence is written, the pairs are marked done
  (`budget_halt_kept_results`), and only the refused calls run again on
  resume. At the envelope boundary, sources the cut-off round already read
  keep their evidence and stay admitted; only unread sources are held as
  `not_extracted_envelope_budget`.
- `pytest` tests the checkout it runs in. `tests/conftest.py` puts that
  checkout's `src/` first, so a virtualenv whose editable install points at
  another worktree no longer runs the suite against stale code. The runbook
  explains how to pick the checkout the CLI loads.
- A source's tier no longer depends on the last claim it was read against.
  The Extractor-Evaluator's per-excerpt proposals keep the best tier earned,
  within the ceiling, and a lower proposal is logged as `tier_kept_best`. In
  one golden-set run, three primary studies earned T2 on the direct claim and
  ended at T3 after a side claim. The Critic's tier challenge and a human
  decision still set the tier outright.
- An `insufficient_evidence` card now says what the gate counted: the
  independent supporting T1/T2 groups against the three needed, and how many
  contradicting and neutral sources it lists only for context. Supporting
  excerpts come first. One card listed seven T2 sources when two supported
  the claim; the grade itself was right.
- Neutral-only sources are no longer excluded as `OFF_TOPIC` with no note
  (59 in one run). They are disclosed as `NO_STANCE`.
- A draft can no longer fail `unaccounted_sources` on an admitted source that
  no revision could cite. Before drafting, code holds an admitted source with
  no committed excerpt as pending `UNVERIFIABLE` (`no_committed_excerpt`) and
  logs `synthesis_accounting`. One run failed three drafts on such a T1
  source after every extractor reply for it was rejected as a claim mismatch.
  The claim-echo comparison now folds case, whitespace, typographic quotes
  and dashes, trailing punctuation, and UK/US spelling, and the extractor is
  told to copy the claim exactly.
- The follow-up envelope budget is enforced inside a round, at each model
  call, not only before the round. A round that reaches the cap stops
  (`envelope_boundary_stop`), holds unread sources as pending `UNVERIFIABLE`
  (`not_extracted_envelope_budget`), and waits on the spend card. The overshoot
  is at most the calls already in flight. The `krios status` envelope spend now
  counts follow-up rounds only; it counted synthesis too, so one run read
  $2.51 against a $1.50 envelope (about $1.57 was follow-up spend).
- New contradictions on a claim the researcher already decided no longer open
  a blocking card after every round. A pair that is not materially new is
  attached as a qualifier under the earlier decision
  (`contradiction_qualified`). Materially new pairs (a contradictor that
  outranks every settled one, or unsettled T1/T2 contradictors reaching three
  independent groups) share one card per claim. `settled_contradictions =
  "card"` keeps the old behavior.
- Excluded and non-cited sources in the report show the note from their last
  status change next to the reason code, for example `DUPLICATE
  (superseded_by_published_version:...)`.
- The test suite unsets `OPENALEX_MAILTO`, so a shell set up for live runs no
  longer fails a retrieval test.

- The release workflow attaches the test and coverage reports again. The
  `release-reports` job ran `gh release upload` with no checkout and no
  `--repo`, so it failed for v1.1.0 and the reports were never attached.

### Documentation

- README section "Roadmap and known limitations": mapping KRIOS controls to
  the MAESTRO agentic-AI threat-modeling framework is not in this release
  and is planned for a future one. The MAESTRO layer tags in
  `docs/testing.md` are a reading aid, not that mapping.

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
