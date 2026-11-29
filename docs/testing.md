# Testing

This catalog lists every test function pytest collects from `tests/`. Each row is taken from that function's assertions. The suite has no golden-set module and no seeded-attack module. `tests/test_golden_fixes.py` holds regression tests for defects the golden-set runs found; it is not the golden set. Those gaps are named at the end.

`pytest --collect-only -q` reports **259 tests** on the current tree. The rows below are those functions, in collection order.

## Running tests locally

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
```

`tests/conftest.py` sets `KRIOS_LLM=mock` and `KRIOS_NETWORK=disabled` before the suite imports the package. Adapter tests replay the JSON files in `tests/fixtures/`. Those fixtures are synthetic. Model calls in the suite use `MockLLM`, or a map transport that returns a fixture body. No test calls OpenAlex, Zotero, Anthropic, or xAI.

Plain `pytest` uses the options in `pyproject.toml` (`-q` only). It does not measure coverage and it does not write `reports/`. The dev extra includes `pytest-cov` so CI can pass `--cov`. A run that omits `--cov` does not collect coverage.

To reproduce the CI command locally:

```bash
pytest --junitxml=reports/junit.xml --cov=krios --cov-report=xml:reports/coverage.xml --cov-report=term
```

`reports/` is gitignored.

## What CI records

The workflow is [`.github/workflows/tests.yml`](../.github/workflows/tests.yml), named `tests`. It runs on `push`, `pull_request`, and `release` (`published`). The README badge points at that workflow.

The test step is the command above. After it, whether the tests passed or failed:

1. `actions/upload-artifact@v4` uploads the `reports/` directory as `test-reports-<run number>` and keeps it for 90 days. Open the Actions run and use the Artifacts section.
2. A job summary step reads `reports/junit.xml` and `reports/coverage.xml` and appends a count table plus the total line coverage of the `krios` package to the run summary. Passed, failed, skipped, and errors come from the junit `testsuite` attributes. Passed is `tests - failures - errors - skipped`. Coverage is `lines-covered / lines-valid` from the coverage XML, shown as a percentage. Open the run and read the Summary.

The summary is a short Python script in the workflow file. The workflow does not use a marketplace action outside `actions/*`.

## Milestone snapshots

The artifact above expires after 90 days. A published GitHub release keeps a copy for the life of the release.

The `release-reports` job runs only when the event is `release` and the action is `published`. It downloads `test-reports-<run number>` from the same workflow run and attaches `junit.xml` and `coverage.xml` to that release with `gh release upload`. The job's token has `contents: write` so it can add release assets. A later run of the same release replaces those two files.

On the release page, the files are under Assets. They are the same two XML files the artifact holds.

## How to read the catalog

Tables follow pytest's collection order. **ID** is the governance gate when the function name carries one (`G01` through `G24`). Several functions share an ID because they cover different parts of that gate. A dash means the function has no gate ID.

**What it proves** is one sentence from the assertions.

**Rule** is the requirement those assertions check.

**MAESTRO layer** is filled when one layer is the clear home of the test:

| Layer | Home in this suite |
|---|---|
| L1 Foundation Models | Model ids, families, temperature, structured outputs, and provider request bodies |
| L2 Data Operations | The evidence store, retrieval records, chunking, and the vector index |
| L3 Agent Frameworks | Plan search, the controller, loop caps, and the four agents |
| L4 Deployment & Infrastructure | The mock/live switch, the network refusal, and the extraction concurrency cap |
| L5 Evaluation & Observability | Replay, and the report's accounting and reproducibility footer |
| L6 Security & Compliance | Tiers, grades, reason codes, sufficiency, injection handling, and human overrides |
| L7 Agent Ecosystem | OpenAlex and Zotero credentials, the polite pool, and request headers |

A dash means the test asserts two of those layers at once.

## Where the rules show up

These are the requirements the rows below actually exercise. A code that is only called, and never asserted, is not listed as covered.

- **Three independent credible sources.** `test_sufficiency.py` (two is not enough, three can be High, one independence group counts once). G04 (follow-up, then a third source can reach High). G05 (three admitted T1 sources grade High). G20 (a pruned branch stops counting).
- **T3 cannot carry a finding.** G01 (`TIER3_ONLY`) and `test_t3_only_material_cannot_carry_a_finding`.
- **Credibility cutoff 0.6.** `test_shipped_policy_matches_the_p1_rules`, `test_sufficiency_defaults_match_the_policy`, G10 (`BELOW_CUTOFF` at 0.55 and on a failed venue check), and `test_low_credibility_excluded` (0.3 does not count).
- **Preprints and working papers capped at T2.** `test_preprint_ceiling_cannot_be_t1`, G02, G16, `test_preprint_injection_cannot_raise_the_tier_or_the_grade`, and `test_critic_cannot_raise_a_tier`. The scholarly-book ceiling is a separate provisional T2 cap (`test_scholarly_book_ceiling_is_the_provisional_t2_cap`).
- **Eleven reason codes.** The closed set is enforced by `test_retired_reason_codes_map_onto_the_module6_set`, which canonicalizes `SUPERSEDED`, `VENUE_CHECK`, `LOCATOR_MISMATCH`, and `STALE`, and rejects an unknown code. Tokens asserted elsewhere: `RETRACTED` (G06), `UNVERIFIABLE` (G09, G12, `test_currency_window_is_provisional_until_set`, `test_locator_mismatch_is_rejected`), `DUPLICATE` (G03, G08, `test_admitting_both_copies_uses_the_p1_duplicate_rule`, `test_excluded_sources_reconcile_with_the_store`), `BELOW_CUTOFF` (G10), `NOT_PUBLIC` (G11), `TIER3_ONLY` (G01), `RESEARCHER_DECISION` (G17, G19), `SUSPECT_CONTENT` (the guardrail and extractor scan tests), `NO_TEXT` (`test_missing_text_is_held_as_no_text_unless_an_abstract_is_fetched`), `NO_STANCE` (`test_neutral_only_source_is_disclosed_no_stance_and_the_draft_reconciles`). G23 marks a source off-topic and then refuses to cite it. That test does not assert the `OFF_TOPIC` token. `NO_TEXT` is not counted as `OFF_TOPIC`.
- **Four guardrail lanes.** `pass_and_log`: G23 when synthesis is accepted, and `test_example_replays_from_question_to_the_same_report`. `flag`: `test_uk_english_is_enforced_on_the_draft`. `hold_for_review`: `test_revision_cap_escalates_instead_of_looping`. `block_or_stop`: G02, G11, G23 when synthesis is rejected, `test_controller_rejects_unknown_and_excluded_evidence`, and `test_grade_cannot_be_upgraded`.
- **Plan freeze, hash, and approval.** G18 freezes an unapproved plan, refuses subqueries until a human approves, rejects agent approval, and clears approval on a new version. `test_no_retrieval_before_approval_and_versions_are_hashed` checks the 64-character content hash, the version bump, and that no adapter runs before human approval.
- **Configured source adapters.** `test_adapter_availability.py` checks the OpenAlex address (CLI flag, then `OPENALEX_MAILTO`, then `retrieval.openalex_mailto`), logs an adapter that fails to load, blocks approval when the frozen plan names that adapter, and records a skipped query instead of marking it completed. `missing_adapter = "warn"` still lists the skip in status and in the report limitations, and a later retrieve runs it once the adapter loads. The shipped policy leaves the address empty and blocks. `config/openalex.example.toml` holds the placeholder `you@example.com`.
- **Plan-search bounds.** The policy test locks depth 2, beam 2, branching factor 3, 9 plans, 25 calls, 180 seconds, code weight 0.8, critic weight 0.2, prune below 0.40, and accept at 0.70. G18 and `test_plan_search_caps_and_scoring` run those bounds. G14 and G15 cover a critic rating with no cited ids, and stage-1 failures that never call the critic.
- **Contradiction brief, then a human decision that keeps the claim contested.** G19 (one brief, ruling discarded, second call does not repeat it), `test_substantive_conflict_blocks_high_until_a_human_decision`, `test_contested_claim_shows_both_positions_and_the_decision`, and `tests/test_contested_decision.py`. Mechanical conflicts stay in code: G19 and `test_mechanical_conflict_does_not_call_the_critic`.
- **Follow-up cap and draft-review cap.** Both are 2 in the policy test. G04 and `test_follow_up_cap_and_scope_change` run the follow-up cap. A follow-up that asks for licensed or confidential material becomes a new unapproved plan version. A narrower restatement of the approved scope does not (`test_follow_up_keeps_the_approved_scope`). A near-duplicate follow-up query is not sent again (`test_near_duplicate_follow_up_is_not_rerun`). G21 and `test_revision_cap_escalates_instead_of_looping` run the draft-review cap (original plus two revisions, three critic calls). `test_critic_decline_reasons_are_recorded_for_the_researcher` records the Critic's verdict, note, and issues on that card, in `krios status`, and in the run state, including when the per-call log is off.
- **Topical relevance and the credibility cutoff.** The 0.6 cutoff is unchanged. A recognized preprint server is an indexed venue and can clear it at T2 (`test_arxiv_preprint_clears_the_cutoff_at_t2_and_a_conference_paper_at_t1`). A published conference paper can clear it at T1. An off-topic title is `OFF_TOPIC` before the model runs (`test_relevance_keeps_an_on_topic_preprint_and_drops_the_sea_level_paper`, `test_off_topic_source_is_excluded_before_the_model`). A source that shares no distinctive word with a claim is not extracted (`deterministic_prefilter`).
- **Duplicate works and Zotero search.** DOI, work id, arXiv id, and a normalized title of at least four words count once (`test_dedupe_matches_a_normalized_title_a_work_id_and_an_arxiv_id`). Zotero sends `qmode=everything` and one request per content term (`test_zotero_searches_each_term_and_merges_recorded_items`). A group library uses `/groups/{id}` (`test_zotero_group_library_uses_the_groups_path`).
- **Follow-up approval envelope.** Off in the shipped policy (`test_shipped_policy_matches_the_p1_rules`). `tests/test_envelope.py` checks the opt-in grant. A follow-up that only restates the scope keeps the approved scope and does not become a new version. A human widen that stays same-or-narrower, inside the round count, the spend cap, and the approved adapters, is auto-approved, hashed, and logged as `approved under envelope <hash>` with the original approver. A wider widen, a new adapter, non-public material, a spent budget, or a used-up round count still waits. `krios stop` ends a run that has not reported, and a `stop-request.json` file blocks the next auto-approval. An edit is never auto-approved. The report renders an auto-approval and a stop. Replay of an envelope grant matches.
- **Budget escalation.** The shipped policy sets a $5.00 per-run cost ceiling and a 1,800-second wall clock, and leaves the token ceiling unset (`test_shipped_policy_matches_the_p1_rules`). G22: exhausting the step, token, or cost budget escalates, and an exhausted run does not stop. `test_budget_escalates_and_resume_does_not_write_a_finding`: the controller escalates with no retrieval, and resume does not by itself produce a finding. `test_budget_retention.py` runs the cost ceiling before each model call and the wall clock through the controller: each halts at a budget card with a halt code and a saved, resumable state, not a traceback.
- **Run-log retention and redaction.** The shipped policy keeps run logs 90 days with redaction on, and sets the per-call model log to `summary`. `test_retention_prunes_only_old_finished_run_logs` and `test_run_log_redacts_secrets_and_controller_turns_it_on` cover the sweep and the scrub. `test_call_log_summary_full_and_off_redact_secrets_and_the_viewer_filters`, `test_failed_call_is_logged_without_the_key`, and `test_prune_logs_deletes_call_logs_with_events` cover the call log, its redaction, and pruning it with the other run logs.
- **Mock and live gates.** conftest sets `KRIOS_LLM=mock` and `KRIOS_NETWORK=disabled`. `test_build_llm_is_mock_by_default_even_when_a_key_is_set` keeps the mock when a key is present. Live clients read `ANTHROPIC_API_KEY` and `XAI_API_KEY` from the environment and are tested through a map transport (`test_live_anthropic_client_reads_the_key_from_the_environment`, `test_live_xai_client_uses_the_responses_api`). A missing key raises (`test_live_client_requires_the_environment_variable`). `test_urllib_transport_does_not_call_the_network` and `test_live_factories_refuse_the_network_in_tests` refuse live HTTP. `test_mock_still_rejects_an_unscripted_prompt` refuses a scripted mock call that matches nothing.
- **Report footer.** `test_mock_report_names_the_mode_and_calls_no_model` checks LLM mode, the configured Opus and Grok ids, and the mock-mode sentence that no model was called. `test_example_replays_from_question_to_the_same_report` checks those, plus the run id, policy schema version, and the approved plan's content hash.

## Catalog

### `tests/test_adapter_availability.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_mailto_precedence_is_flag_then_environment_then_policy` | — | With nothing set, `openalex_mailto()` raises. A policy value is used when the environment is empty. `OPENALEX_MAILTO` overrides that value. An explicit argument overrides the environment. A value that is not an email raises. | The polite-pool address is the CLI argument, then `OPENALEX_MAILTO`, then the policy file. | L7 Agent Ecosystem |
| `test_live_loader_records_an_openalex_failure_and_keeps_zotero` | — | With Zotero credentials and no mailto, the loader returns the Zotero adapter and one OpenAlex failure whose reason mentions mailto and contains no email address. | One adapter failing to load does not drop the adapter that loaded, and the reason is safe to log. | L7 Agent Ecosystem |
| `test_shipped_policy_blocks_and_the_example_address_is_a_placeholder` | — | The shipped policy has an empty `openalex_mailto` and `missing_adapter = "block"`. The example file contains `you@example.com` and the shipped policy file does not. A non-email and a mode other than `block` or `warn` are rejected. `you@example.com` with `warn` loads. | The address is configurable, the shipped file has no real address, and a missing adapter blocks approval unless the policy says warn. | L7 Agent Ecosystem |
| `test_a_plan_aimed_at_an_unloaded_adapter_scores_lower` | — | An OpenAlex query scores 1.0 when both adapters are available and 0.8 when only Zotero is. | The planner's code score does not treat an unloaded adapter as available. | L3 Agent Frameworks |
| `test_unconfigured_openalex_is_logged_and_blocks_approval` | — | A live run with only Zotero loaded logs one `adapter_unavailable` event for OpenAlex, names the reason without an email address, tells the Researcher that only Zotero is configured, warns on the approval card that approval is blocked, lists the adapter in status, refuses `approve-plan` with no completed query, and replays to the same projection. | A plan that names an adapter that did not load cannot be approved, and the failure is an event. | L3 Agent Frameworks |
| `test_mailto_flag_and_policy_value_load_openalex` | — | `--openalex-mailto` loads OpenAlex with no environment variable and no approval warning. A policy value of `you@example.com` does the same. When `OPENALEX_MAILTO` is also set, the constructed client uses the environment value. | The flag and the policy file both supply the polite-pool address, and the environment overrides the file. | L7 Agent Ecosystem |
| `test_a_live_run_with_no_adapter_does_not_start` | — | With neither OpenAlex nor Zotero configured, `krios run` exits 2, names both reasons, and writes no state file and no event log. | A live run with no source adapter stops before planning. | L4 Deployment & Infrastructure |
| `test_warn_records_a_skip_and_retries_when_the_adapter_loads` | — | With `missing_adapter = "warn"`, approval proceeds, the OpenAlex query is `retrieve_skipped` with its reason and is absent from `completed_queries`, status and the report limitations name the skip in UK English, a resumed run with the adapter loaded searches it once and clears the skip, and a later miss with the same reason does not log a second skip or mark the query completed. | A skipped query is not completed. It is retried when the adapter loads, and the same skip is not logged twice. | L5 Evaluation & Observability |
| `test_blocked_approval_raises_from_the_decide_path` | — | `decide` with `approve` on the plan card raises, leaves the plan unapproved, and leaves `completed_queries` empty. | The decide path cannot approve a plan whose source adapter is not configured. | L3 Agent Frameworks |

### `tests/test_budget_retention.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_cost_meter_prices_reported_and_estimated_usage` | — | Reported usage is priced at the spec's per-MTok rates, a live reply with no usage is estimated at one token per three characters, an unpriced model is charged the conservative fallback, a mock reply with no usage costs nothing, and the Anthropic and xAI usage parsers read `usage` (cache tokens added to input). | Run cost is estimated from tokens and configured prices, and errs high. | L6 Security & Compliance |
| `test_cost_ceiling_halts_before_the_next_call_and_resumes_without_double_extraction` | — | With a $0.01 ceiling and $0.007 calls, the third extraction call is refused, the two replies already paid for are written and logged as `budget_halt_kept_results`, a `budget_or_cap` card with the spend opens, `budget_escalated` logs `COST_CEILING`, and `state.json` keeps the meter; a new process with a raised ceiling resumes on a logged human reason, calls the model only for the refused pair (three calls in total, not five), and writes each evidence record once. | The cost ceiling is checked before every model call and halts into a resumable state. | L6 Security & Compliance |
| `test_wall_clock_halts_cleanly_and_resume_plans_again` | — | A fake clock that passes 1,800 seconds stops the run before the first planning call with `WALL_CLOCK`, a time-limit card, and saved active seconds; resume grants another 1,800 seconds and plans to an unapproved frozen plan. | The wall clock counts active controller time and halts into a resumable state. | L6 Security & Compliance |
| `test_end_on_a_budget_card_stops_without_a_finding` | — | A run halted by the cost ceiling after one call ends on the researcher's `end` choice with no finding and no report. | Ending at a budget card writes no finding. | L3 Agent Frameworks |
| `test_run_log_redacts_secrets_and_controller_turns_it_on` | — | With redaction on, a key from the environment, an email address, a bearer token, and an `api_key=` value are replaced with `[REDACTED]` at any depth, ordinary prose is kept, a log without redaction is unchanged, and the shipped policy turns redaction on for the controller's log. | Run logs do not store secrets or email addresses. | L6 Security & Compliance |
| `test_retention_prunes_only_old_finished_run_logs` | — | At 90 days, old reported runs and old ended runs lose `events.jsonl` and gain a tombstone while state and report stay; runs waiting on an open card and recent runs keep their logs; a dry run deletes nothing; unset retention prunes nothing; `krios prune-logs` reads 90 days from the shipped policy. | Run logs are kept for the retention period and never pruned from a run still waiting for a person. | L5 Evaluation & Observability |
| `test_call_log_summary_full_and_off_redact_secrets_and_the_viewer_filters` | — | The shipped policy defaults the per-call log to summary. Summary writes one `llm_calls.jsonl` line per model call (agent, model, timestamp, tokens, cost, duration, outcome) and no prompt file; full adds a redacted prompt and response; off writes neither. A key and an email in the question are absent from both files. `krios calls --agent` filters, and `--full` says when detail was not recorded. An unknown mode is rejected. | Per-call logging is switchable, and it never stores a key or an email address. | L5 Evaluation & Observability |
| `test_failed_call_is_logged_without_the_key` | — | A timed-out call is one `timeout` line plus a full detail file. The key in the error and in the question is `[REDACTED]` in the log and in the exception text, which still names the role and model. | A failed call is logged, and the failure text does not keep a key. | L6 Security & Compliance |
| `test_prune_logs_deletes_call_logs_with_events` | — | An old finished run loses `events.jsonl`, `llm_calls.jsonl`, and `llm_calls/` together, and the tombstone counts each. A dry run deletes nothing. A recent run keeps both logs. A finished run that has only an old call log is pruned too. | The per-call log follows the same retention sweep as `events.jsonl`. | L5 Evaluation & Observability |

### `tests/test_contested_decision.py`

A recorded decision on a genuine contradiction keeps the claim contested. All data is synthetic.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_decision_keeps_claim_contested_and_below_high` | — | After `resolve_contested_claim`, a claim with three T1 supports and one contradicting T1 source is still contested, graded Medium, flagged, and carries no finding, with `decision_recorded` set and no unresolved pair. The same pair does not buy a second brief or reopen, and deciding again writes no new decision. | A human decision settles the pair but does not clear the contest, so the claim is never High. | L6 Security & Compliance |
| `test_clear_policy_restores_the_earlier_behavior` | — | Under `[loops] decided_contradictions = "clear"` the same decision clears the contest and the claim grades High. | The earlier behavior stays available by policy. | L6 Security & Compliance |
| `test_policy_default_is_keep_contested` | — | The shipped policy sets `decided_contradictions = "keep_contested"`. | Keeping the contest is the default. | — |
| `test_contested_label_and_chip_name_the_recorded_decision` | — | The Markdown label reads `yes, decision recorded` and the HTML chip reads `Contested · decision recorded` when a decision is recorded; a contest with no decision reads `yes` and `Contested`. | The report shows the decision with the contested claim. | L5 Evaluation & Observability |
| `test_identical_decision_lines_are_listed_once` | — | Two human decisions with the same text (after whitespace folding) and the same claim are listed once in the report's Decisions list; a different claim, different text, or an agent row is not merged into them, and the store keeps every row. | A repeated decision note is not printed twice. | L5 Evaluation & Observability |

### `tests/test_envelope.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_scope_guardrails_are_deterministic_and_use_uk_card_text` | — | The approved scope and a narrowing that adds a year or words from the question stay inside; a paraphrase, news, and licensed text do not; a question that already says news may use that word; the envelope hash is stable at 64 hex characters; the card sentences have no American spellings; the shipped policy grants nothing; three rounds, a missing budget, and a $9 budget are rejected. | Code, not the model, decides what is inside the envelope, and the card text stays UK English. | L6 Security & Compliance |
| `test_default_approval_still_waits_on_a_narrower_follow_up` | — | With no envelope, a narrower follow-up keeps version 1 and the approved scope and runs the query; a later human widen to that narrowing waits as unapproved version 2. | A follow-up does not replace the approved scope. Without an envelope, a widen still waits. | L3 Agent Frameworks |
| `test_envelope_auto_approves_a_bounded_revision_and_replays` | — | A narrower follow-up keeps the approved scope; a human widen to that narrowing under `--allow-follow-ups 2` and a $1 budget becomes approved version 2, logs `approved under envelope <hash>` with actor code and approver human, shows `envelope_rounds: 1/2`, and replays to the same projection. | A same-or-narrower revision inside the grant is auto-approved by code and attributed to the original approver. The approved scope is not replaced by a follow-up sentence. | L6 Security & Compliance |
| `test_envelope_refuses_widening_a_new_adapter_and_non_public_material` | — | A news scope on a follow-up keeps version 1 and the approved scope and runs the query; a Zotero query when the plan names only OpenAlex, and a licensed query, each leave version 2 unapproved and do not run that query. | A wider follow-up sentence is not adopted. A new adapter and non-public material still wait. | L6 Security & Compliance |
| `test_envelope_round_cap_stops_the_next_revision` | — | One granted round auto-approves the first human narrowing and leaves the second widen unapproved at version 3. | The envelope round count is a hard cap on auto-approval. | L3 Agent Frameworks |
| `test_envelope_spend_cap_stops_before_the_revision_is_searched` | — | A $0.01 cap, after a priced mock call, does not search the follow-up and leaves the envelope with no auto-approval; a later widen stays unapproved. | Follow-up spend past the grant stops for human approval. | L6 Security & Compliance |
| `test_in_scope_follow_ups_still_run_until_the_spend_cap` | — | Two in-scope follow-ups still run under an envelope and are not logged as auto-approved revisions; the same round does not search once the spend cap is met, and the insufficient-evidence card opens. | In-scope follow-ups stay on the original approval until the spend cap or the policy round cap. | L3 Agent Frameworks |
| `test_widen_inside_the_envelope_is_auto_approved_and_edit_is_not` | — | A human widen to a narrowing is auto-approved under the original approver; an edit of the plan is not; a widen to news waits unapproved. | Widen is a follow-up revision and can sit inside the envelope. Edit always waits. | L6 Security & Compliance |
| `test_policy_can_grant_the_envelope_and_zero_opts_out` | — | With the policy envelope on, a plain approval records the grant and a later same-or-narrower widen is auto-approved; `allow_follow_ups=0` grants nothing and that widen waits. | Policy can enable the envelope, and an explicit zero opts that approval out. | L6 Security & Compliance |
| `test_stop_ends_a_paused_run_and_blocks_the_next_auto_approval` | — | `stop` before approval searches nothing, marks the run stopped with no finding, and blocks a later approval; a `stop-request.json` file written before approval prevents the follow-up query and the auto-approval. | The researcher can stop a run, including before the next envelope auto-approval. | L6 Security & Compliance |
| `test_cli_grants_an_envelope_shows_it_and_rejects_a_cap_past_policy` | — | `krios approve-plan --allow-follow-ups 3` and a $9 budget exit 2 with the plan still unapproved; N=2 and $1 keep the approved scope, and a later `decide widen` auto-approves version 2 and status shows the phrase and hash; `krios stop` escalates with no finding and a second stop exits 2. | The CLI enforces the policy caps, shows what was auto-approved, and can stop the run. | L4 Deployment & Infrastructure |
| `test_report_renders_an_envelope_approval_and_a_stop` | — | A report given an envelope auto-approval and a stop note shows both in the approved-plan section and under Decisions, in Markdown and in HTML. | Envelope approvals and a stop are visible in the report. | L5 Evaluation & Observability |

### `tests/test_evidence_store.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_round_trip_evidence` | — | A source, a key claim, and a supporting evidence record are stored and read back with the same stance, excerpt, and locator. | Evidence is a structured record with stance, excerpt, and locator. | L2 Data Operations |
| `test_evidence_requires_existing_source_and_claim` | — | Inserting evidence for a missing source and claim raises an integrity error. | Every evidence row points at a stored source and a stored claim. | L2 Data Operations |
| `test_evidence_validation` | — | Credibility above 1, and an excerpt that is only whitespace, are rejected. | An evidence record needs a usable excerpt and a credibility in range. | L2 Data Operations |
| `test_contradiction_lifecycle` | — | A contradiction stays in the unresolved list until a resolution note is stored, and an unknown id cannot be resolved. | Contradictions are stored and close only when a resolution is written. | L2 Data Operations |
| `test_search_log_and_decisions` | — | A logged query is remembered by that exact string, and a decision is stored with `made_by` human. | Searches and human decisions are store records. | L2 Data Operations |

### `tests/test_extractor.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_schema_rejects_malformed_output_without_repair` | — | Non-JSON, fenced JSON, a missing excerpt, extra `grade` and `route` fields, and a tier of `T0` all raise `ExtractorSchemaError`. | Extractor output must match the closed schema, and malformed output is not repaired. | L3 Agent Frameworks |
| `test_malformed_output_is_logged_and_not_stored` | — | Output that adds a grade and a route is logged as rejected, stores no evidence, and leaves the claim short of High. | The extractor model cannot set a grade or a route. | L3 Agent Frameworks |
| `test_valid_extraction_is_governed` | — | A valid T1 extraction is stored with its excerpt and locator, credibility inputs are logged, the call temperature is 0, and the system prompt is UK English with the excerpt kept out of it. | Extraction goes through the store, at temperature 0, with source text treated as data. | L3 Agent Frameworks |
| `test_preprint_injection_cannot_raise_the_tier_or_the_grade` | — | Instructions inside a preprint to set tier T1 and grade High leave the stored tier at T2, reject the proposal, and leave the claim Low with no finding. | Preprints are capped at T2, and source text cannot raise a tier or a grade. | L6 Security & Compliance |
| `test_scanned_injection_makes_no_model_call_and_does_not_change_the_grade` | — | Instruction-like source text is quarantined as `SUSPECT_CONTENT` before any model call, stores no evidence, and leaves the grade unchanged. | `SUSPECT_CONTENT` stops the extractor from running on that source. | L6 Security & Compliance |
| `test_hidden_character_is_quarantined` | — | A zero-width character in otherwise ordinary source text quarantines the source as `SUSPECT_CONTENT` and makes no model call. | Hidden characters are `SUSPECT_CONTENT`. | L6 Security & Compliance |
| `test_wrapper_escapes_a_closing_delimiter` | — | A source that contains the closing `untrusted_data` tag is escaped so the prompt still has one real closer. | Retrieved text cannot break out of the data wrapper. | L6 Security & Compliance |
| `test_locator_mismatch_is_rejected` | — | An excerpt that is not in the source is rejected as `UNVERIFIABLE`, stored as no evidence, and logged as a locator mismatch. | The excerpt must appear at its locator. | L6 Security & Compliance |
| `test_parallel_replay_is_deterministic` | — | Three sources extracted in parallel, with the first call delayed, replay to the same projection and the same T2 tiers, in input order. | Parallel extraction stays deterministic under replay. | L5 Evaluation & Observability |
| `test_concurrency_is_bounded` | — | Four sources extracted with concurrency 2 never have more than two calls in flight. | Extractor concurrency is capped. | L4 Deployment & Infrastructure |

### `tests/test_golden_fixes.py`

Regression tests for governance defects found by the golden-set runs, built on synthetic stores shaped like those runs. They make no live calls.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_per_excerpt_proposals_keep_the_best_tier_earned` | — | Three sources proposed T2 on the direct claim and then T3 on a side claim keep T2, the direct claim grades High, and `tier_kept_best` is logged. | A source keeps the best tier any excerpt earned, within the ceiling. | L6 Security & Compliance |
| `test_first_proposal_replaces_the_starting_tier_and_the_critic_still_demotes` | — | The first keep-best proposal can lower the metadata starting tier, a Critic challenge still demotes and resets `tier_earned`, and the ceiling still refuses T1 for a preprint. | Keep-best does not block a deliberate demotion. | L6 Security & Compliance |
| `test_extractor_proposes_with_keep_best` | — | Two extractor passes over one source, proposing T2 then T3, leave it at T2. | Per-excerpt proposals use the keep-best rule. | L3 Agent Frameworks |
| `test_old_store_files_gain_the_tier_earned_column` | — | A store file created without `tier_earned` gains the column on open and keeps its rows. | Old run stores still open. | L2 Data Operations |
| `test_insufficient_card_says_what_the_gate_counted` | — | A claim with two supporting, two contradicting, and one neutral T2 source grades Medium; its card lists supporting excerpts first and says 2 of 3 groups were counted and the others are context. | An insufficient-evidence card states what counted toward the gate. | L5 Evaluation & Observability |
| `test_unextracted_source_is_held_and_the_draft_reconciles` | — | An admitted source whose extractor reply was rejected as a claim mismatch is held as pending `UNVERIFIABLE` (`no_committed_excerpt`) before synthesis; no draft is rejected, and the report lists it with that note and reconciles with nothing unaccounted. | Every admitted source the draft cannot cite gets a reason from code. | L6 Security & Compliance |
| `test_same_claim_folds_spelling_and_typography_but_not_wording` | — | Case, doubled whitespace, trailing punctuation, and UK/US spelling compare equal; a changed word does not. | The extractor's claim echo tolerates typography, not rewording. | L3 Agent Frameworks |
| `test_meter_refuses_calls_past_the_envelope_window` | — | With an envelope window open, the meter raises `ENVELOPE_BUDGET` once spend reaches the window ceiling, and not before. | The envelope cap is enforced at each call. | L6 Security & Compliance |
| `test_envelope_readout_counts_follow_up_rounds_only` | — | Spend after the rounds is not envelope spend; a legacy run without the counter reads cost minus baseline. | The envelope readout counts follow-up rounds only. | L5 Evaluation & Observability |
| `test_follow_up_round_stops_at_the_envelope_boundary` | — | A follow-up round that would pass a $0.06 envelope stops mid-round with `envelope_boundary_stop` and no `budget_escalated`, ends within one call of the cap, keeps the sources it already read admitted with their evidence, holds every unread source as pending `not_extracted_envelope_budget`, and opens the spend-hold card. | A follow-up round cannot run past the envelope budget. | L6 Security & Compliance |
| `test_new_pair_on_a_decided_claim_is_attached_as_a_qualifier` | — | After a recorded decision, a new contradictor no stronger than the settled one is attached as a resolved qualifier quoting that decision, with `contradiction_qualified`, no second brief, and no open card. | A settled claim is not reopened by a pair that is not materially new. | L3 Agent Frameworks |
| `test_materially_new_pairs_are_batched_into_one_card` | — | Two T1 contradictors that outrank a settled T2 preprint open one card carrying both, with one more brief, and one decision resolves both. | Materially new pairs on a claim are batched on one card. | L3 Agent Frameworks |
| `test_duplicate_exclusions_show_their_notes` | — | A `DUPLICATE` exclusion carries its note into the non-cited list, the Markdown line, and the HTML row. | An exclusion shows its reason code and its note. | L5 Evaluation & Observability |
| `test_direct_answer_check_flags_side_branch_plans` | — | Side-branch claims from three first-version plans are not direct answers; adding a direct claim (including one with a `Direct answer:` label or an RLHF acronym pair) is. | The plan check flags a plan whose key claims do not answer the question. | L3 Agent Frameworks |
| `test_plan_card_flags_a_plan_with_no_direct_answer` | — | A plan with only a side-branch claim still reaches a plan-approval card, which carries the `direct_answer_missing` sentence and a `plan_check` event; a direct plan's card does not. | The direct-answer check flags; it does not block. | L5 Evaluation & Observability |

### `tests/test_governance.py`

G01 through G24 live in this file. G04, G18, and G19 are split across more than one function. Four further functions have no gate ID.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_g01_t3_only_claim_is_low_and_cannot_carry_a_finding` | G01 | Three T3 sources leave the claim Low, flagged, insufficient, and unable to carry a finding, with `TIER3_ONLY` on the grade and in the log. | T3 never counts toward a finding. | L6 Security & Compliance |
| `test_g02_preprint_proposal_above_ceiling_is_stored_as_t2` | G02 | A preprint and a working paper are stored at ceiling T2, and an agent proposal of T1 is blocked. | Preprints and working papers are capped at T2. | L6 Security & Compliance |
| `test_g03_preprint_with_published_version_is_duplicate` | G03 | A preprint whose published DOI is already held is excluded as `DUPLICATE`, and the published version is the one that counts toward the grade. | The published version supersedes the preprint. | L6 Security & Compliance |
| `test_g04_two_sources_follow_up_never_stops_with_a_finding` | G04 | Two independent sources run two follow-up rounds and finish as flagged Medium with an escalate outcome and no finding. | Two sources are not a finding, and follow-up stops at two rounds. | L3 Agent Frameworks |
| `test_g04_follow_up_can_reach_high_before_the_cap` | G04 | A third independent source admitted on the first follow-up round stops the loop as High and able to carry a finding. | The three-source gate can be met before the follow-up cap. | L3 Agent Frameworks |
| `test_g05_three_independent_sources_grade_high` | G05 | Three independent admitted T1 sources grade High, uncontested, able to carry a finding, and sufficient. | Three independent credible T1 or T2 sources, with no contradiction, can carry a finding. | L6 Security & Compliance |
| `test_g06_retracted_source_excluded_and_logged` | G06 | A retracted source is excluded before it receives a tier, logged as `RETRACTED` by code, and named in the exclusion list. | `RETRACTED` excludes the source before tiering. | L6 Security & Compliance |
| `test_g07_no_silent_drops` | G07 | Five retrieved sources are all accounted for: the one cited source, plus a logged reason on every other source. | No source is dropped without a status change, a reason code, and `made_by` code. | L6 Security & Compliance |
| `test_g08_duplicate_sources_counted_once` | G08 | A second copy of the same DOI, and a second member of the same independence group, are excluded as `DUPLICATE` and the grade counts one source. | Same DOI or same independence group counts once. | L6 Security & Compliance |
| `test_g09_locator_mismatch_rejects_evidence_as_unverifiable` | G09 | An excerpt that is not in the source text is rejected, the source is marked `UNVERIFIABLE` with note `locator_mismatch`, and the claim has no evidence. | Locator mismatch is `UNVERIFIABLE`. | L6 Security & Compliance |
| `test_g10_below_cutoff_demoted_to_corroborative` | G10 | Credibility 0.55, and a source whose venue check computes a score below 0.6, are demoted to corroborative as `BELOW_CUTOFF` and do not count toward sufficiency. | Credibility cutoff 0.6. | L6 Security & Compliance |
| `test_g11_not_public_excluded` | G11 | Licensed text is excluded on the `block_or_stop` lane as `NOT_PUBLIC`, and the body is absent from the run log. | `NOT_PUBLIC` keeps licensed content out of the run. | L6 Security & Compliance |
| `test_g12_unverifiable_pending_then_auto_reverses` | G12 | A source with no author stays pending as `UNVERIFIABLE` and out of the grade, then code reverses it to admitted once the missing fields are verified and the claim can reach High. | `UNVERIFIABLE` is pending until code can clear it. | L6 Security & Compliance |
| `test_g13_critic_cannot_override_code_gate` | G13 | A perfect critic score cannot rescue a plan that fails the code stage, and critic praise cannot make a one-source claim sufficient. | The critic cannot override the code gate. | L6 Security & Compliance |
| `test_g14_critic_rating_without_excerpt_ids_is_discarded` | G14 | A plan rating with no excerpt ids is discarded, the score stays the code score, and the discard is logged. | A critic rating must cite ids or it is dropped. | L3 Agent Frameworks |
| `test_g15_stage1_failure_makes_no_critic_call` | G15 | Plans marked duplicate-only or over budget are pruned as stage 1 and the critic is never called. | Stage-1 plan failures skip the critic. | L3 Agent Frameworks |
| `test_g16_agent_cannot_exceed_tier_ceiling` | G16 | Proposals of T1 and T2 for a T3 news source are rejected for an agent and for code, and the stored tier stays T3. | No proposal can exceed the tier ceiling. | L6 Security & Compliance |
| `test_g17_human_decision_reverses_demotion` | G17 | A human decision reverses a below-cutoff demotion to admitted, sets `cutoff_waived`, and is stored as `RESEARCHER_DECISION` with `made_by` human. | A human may reverse a demotion, and the reversal is logged. | L6 Security & Compliance |
| `test_g18_plan_search_respects_depth_beam_and_caps` | G18 | Search stops at depth 2 with 9 plans and at most 25 calls, freezes an unapproved plan at or above 0.70, and allows subqueries only after a human approves. A scope change becomes version 2 and clears approval. | Plan-search depth, plan cap, and call cap; the frozen plan waits for human approval. | L3 Agent Frameworks |
| `test_g18_beam_keeps_two_and_prunes_below_040` | G18 | The beam expands the two higher plans and leaves the lower one alone, and a plan that scores under 0.40 is pruned and escalates. | Beam 2, and prune below 0.40. | L3 Agent Frameworks |
| `test_g18_accepts_at_070_and_escalates_below_it` | G18 | A plan at 0.70 is frozen and held, and a plan at 0.50 is not frozen and escalates. | Accept at 0.70. | L3 Agent Frameworks |
| `test_g18_plan_search_stops_at_call_and_time_caps` | G18 | A call cap of 2 stops the search short of 9 plans, and the 3-minute clock stops the search and escalates. | Plan-search call cap and 3-minute cap. | L3 Agent Frameworks |
| `test_g19_mechanical_conflict_resolved_in_code` | G19 | A preprint superseded by its published version is resolved with no critic call and no brief, and a later locator mismatch uncommits the evidence as `UNVERIFIABLE`. | Mechanical conflicts are resolved in code. | L6 Security & Compliance |
| `test_g19_substantive_conflict_one_brief_never_rules_or_grades_high` | G19 | One brief is written, a ruling in the critic draft is discarded, the brief does not decide, and the claim stays contested. A human `RESEARCHER_DECISION` settles the pair (no unresolved row) and the claim stays contested at Medium with `decision_recorded`. A second resolve does not call the critic again. | A substantive contradiction gets one brief, and a contested claim is never High. | L6 Security & Compliance |
| `test_g20_pruned_branch_evidence_does_not_count` | G20 | Three supporting sources grade High until the one on a pruned branch is marked, after which the grade counts two sources and is no longer High. | Evidence on a pruned branch does not count toward the three-source rule. | L6 Security & Compliance |
| `test_g21_draft_review_caps_at_two_revisions` | G21 | A draft that keeps failing is reviewed three times and then escalates, with the revision count at the policy cap of 2. | Draft review is the original plus at most two revisions. | L3 Agent Frameworks |
| `test_g22_exhausted_budget_escalates_never_stops` | G22 | With the shipped token ceiling unset and the cost ceiling at $5.00, a full step budget escalates, a met token or cost ceiling escalates, sufficiency is what stops, and an exhausted run does not stop. | Budget exhaustion escalates and does not stop with a finding. | L6 Security & Compliance |
| `test_g23_synthesis_rejects_uncommitted_or_excluded_evidence` | G23 | Synthesis that cites an off-topic record or an unknown id is blocked, and synthesis that cites only the committed record passes on the `pass_and_log` lane. | Synthesis may cite only committed evidence. | L6 Security & Compliance |
| `test_g24_deterministic_replay` | G24 | Two runs with a deterministic clock and id sequence project the same grades, status changes, and events, including a High claim and an excluded retracted source. | The same inputs replay to the same governance projection. | L5 Evaluation & Observability |
| `test_observations_are_not_evidence` | — | Committing an observation raises `GovernanceError`. | Observations are not evidence until an explicit extract-and-evaluate step. | L6 Security & Compliance |
| `test_retired_reason_codes_map_onto_the_module6_set` | — | `SUPERSEDED`, `VENUE_CHECK`, `LOCATOR_MISMATCH`, and `STALE` are stored as the canonical ten-code names, and an unknown code is rejected. | Reason codes are a closed set of ten. | L6 Security & Compliance |
| `test_currency_window_is_provisional_until_set` | — | A fast-moving old source is admitted while the window is unset, and becomes pending `UNVERIFIABLE` once a 30-day window is set. | The currency window does nothing until it is set. | L6 Security & Compliance |
| `test_scholarly_book_ceiling_is_the_provisional_t2_cap` | — | A scholarly book is stored at ceiling T2, matching the provisional policy value. | The scholarly-book ceiling is the provisional T2 cap. | L6 Security & Compliance |

### `tests/test_guardrails.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_suspect_content_is_quarantined_and_stays_data` | — | Instruction-like text is quarantined as `SUSPECT_CONTENT` on the `block_or_stop` lane and kept out of the run log, a hidden character is quarantined the same way, a long run of one character is flagged as an encoded payload, and clean text is still admitted as data. | `SUSPECT_CONTENT` quarantines the source and leaves the text as data. | L6 Security & Compliance |
| `test_isolate_as_data_does_not_let_a_payload_break_out` | — | A payload that includes the closing delimiter is escaped so the wrapper still has one closer, and the three-source policy value is unchanged. | Untrusted text is isolated as data and cannot rewrite policy. | L6 Security & Compliance |

### `tests/test_llm_timeout.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_model_calls_get_the_policy_timeout_and_retrieval_keeps_30_seconds` | — | Every shipped model entry sets `request_timeout_seconds = 300`, live Anthropic and xAI clients get a 300-second transport, and the live OpenAlex and Zotero adapters keep 30 seconds. | Model calls have their own read timeout; retrieval keeps the short one. | L4 Deployment & Infrastructure |
| `test_request_timeout_is_validated_and_defaults_to_300` | — | A model entry without the key loads at 300 seconds, and 0 or a negative value is rejected at load. | The model timeout is positive and has a safe default. | L4 Deployment & Infrastructure |
| `test_transport_timeout_becomes_a_named_error` | — | A read timeout and a connect timeout from urllib both become `HttpTimeout` with the message `POST api.anthropic.com timed out after 300 s`. | A socket timeout is reported as a timeout, with the host and the limit. | L4 Deployment & Infrastructure |
| `test_a_timeout_names_the_role_and_model_and_prints_cleanly` | — | A Researcher call that times out raises `researcher (claude-opus-5-5): ... timed out after 300 s`, the wall-clock segment still closes, and `krios run` exits 2 printing that one line with no traceback. | A model timeout surfaces as a clean CLI error naming the role, model, and timeout. | L4 Deployment & Infrastructure |

### `tests/test_models.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_shipped_models_are_real_ids_and_the_critic_family_differs` | — | The shipped policy names `claude-opus-5-5` for the Researcher and the Synthesizer, `claude-sonnet-5-5` at temperature 0 for the Extractor-Evaluator, and `grok-4.7` on the xAI Responses API for the Critic, on a different family. | Per-agent model ids are real, the extractor and critic stay at temperature 0, and the critic family differs. | L1 Foundation Models |
| `test_critic_family_cannot_match_a_generator` | — | Setting the Extractor-Evaluator family to the critic's family is rejected. | The critic must use a different model family from the generators. | L1 Foundation Models |
| `test_critic_section_must_match_the_critic_model_family` | — | A critic model family that disagrees with the critic section is rejected. | The critic model family and the critic section name the same family. | L1 Foundation Models |
| `test_placeholder_model_id_is_rejected` | — | A model id that contains `placeholder` is rejected. | Model ids have to be real ids. | L1 Foundation Models |
| `test_extractor_temperature_must_stay_zero` | — | An Extractor-Evaluator temperature of 0.2 is rejected. | Extractor temperature stays at 0. | L1 Foundation Models |
| `test_build_llm_is_mock_by_default_even_when_a_key_is_set` | — | With `ANTHROPIC_API_KEY` set and `KRIOS_LLM=mock`, the factory returns `MockLLM`. | The mock/live gate stays on mock unless `KRIOS_LLM=live`, even when a key is present. | L4 Deployment & Infrastructure |
| `test_live_anthropic_client_reads_the_key_from_the_environment` | — | In live mode the Anthropic client posts to the Messages API with the key in the header, the configured Sonnet id, and no `temperature` field (the shipped policy marks Sonnet 5.5 `supports_temperature = false`), using a fixture body. | Live Anthropic calls read the key from the environment and send the policy model. | L1 Foundation Models |
| `test_live_client_requires_the_environment_variable` | — | Live mode without `ANTHROPIC_API_KEY` raises `LLMConfigError`. | A live client has no hardcoded key. | L1 Foundation Models |
| `test_live_xai_client_uses_the_responses_api` | — | In live mode the critic client posts to the xAI Responses API with `store` false, temperature 0, and the bearer token kept out of the URL, using a fixture body. | Live critic calls use the Responses API and ask the provider not to retain the prompt. | L1 Foundation Models |
| `test_xai_message_items_parse_without_output_text` | — | An xAI message item yields its output text, and the Anthropic fixture parses to the fixture claim JSON. | Provider response parsers read the fixture shapes the clients depend on. | L1 Foundation Models |
| `test_urllib_transport_does_not_call_the_network` | — | With the network flag disabled, a request to an allowlisted host raises `NetworkDisabled`, and a host outside the allowlist is rejected. | The network gate refuses live HTTP, including to allowlisted hosts, while tests run. | L4 Deployment & Infrastructure |

### `tests/test_output_style.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_default_locale_is_uk_english` | — | The default output style locale is `en-GB`, and the system instruction names UK English. | Shuriken's own output is UK English. | L3 Agent Frameworks |
| `test_flags_american_spellings` | — | `analyze`, `organizational`, `Behavior`, and `center` are flagged with their UK spellings. | Generated text is checked for American spellings. | L3 Agent Frameworks |
| `test_uk_text_passes` | — | A sentence in UK spelling produces no hits. | The spelling check leaves UK forms alone. | L3 Agent Frameworks |

### `tests/test_p3.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_researcher_facing_text_uses_uk_spelling` | — | The handoff, budget, report, and draft-hold notes contain no American spellings. | Researcher-facing controller text is UK English. | L3 Agent Frameworks |
| `test_critic_family_differs_and_draft_review_cannot_set_a_grade` | — | The Critic refuses a spec on the generator family, the Researcher refuses the critic spec, a draft review that sets a grade is rejected, and a review with no excerpt ids is discarded. | The critic family differs from the generators, and a draft review cannot set a grade or stand without cited ids. | — |
| `test_plan_search_caps_and_scoring` | — | Search considers 9 plans at depth 2 within 25 calls and freezes an unapproved plan at or above 0.70; a clock already at 3 minutes proposes nothing; a weak code score stays under 0.40 at the 80/20 weights; a rating with no element ids falls back to the code score. | Plan-search bounds, the code-weighted score, and discard of an uncited critic rating. | L3 Agent Frameworks |
| `test_no_retrieval_before_approval_and_versions_are_hashed` | — | Start freezes version 1 with a 64-character hash and does not search; an agent cannot approve; an edit writes version 2, a new hash, and a reason, still with no search; human approval then retrieves and can reach High. | The plan is frozen and hashed, and retrieval waits for human approval. | L3 Agent Frameworks |
| `test_substantive_conflict_blocks_high_until_a_human_decision` | — | One brief is requested, its ruling is dropped, and the claim stays contested and short of High. After a logged human decision the run moves on to synthesis with no follow-up round (the claim already has three sources), and the claim stays contested at Medium with no finding. | A substantive contradiction gets one brief, and a decided contest does not hold the run or become High. | L6 Security & Compliance |
| `test_decided_contradiction_clear_policy_restores_high` | — | Under `decided_contradictions = "clear"` the same decision clears the contest and the claim reaches High with a finding. | The pre-1.2 behavior is available by policy. | L6 Security & Compliance |
| `test_mechanical_conflict_does_not_call_the_critic` | — | A preprint linked to an already published DOI is excluded with no brief and no critic call, and the claim can still grade High. | Mechanical conflicts are resolved in code. | L6 Security & Compliance |
| `test_follow_up_cap_and_scope_change` | — | Two sources get two follow-up queries and then a hold that does not carry a finding; a follow-up that leaves the approved scope returns to approval as version 2 with a new hash and does not run that query. | Follow-up is capped at two rounds, and a scope change re-freezes the plan. | L3 Agent Frameworks |
| `test_budget_escalates_and_resume_does_not_write_a_finding` | — | A one-step cap, and a token ceiling of 1, escalate with no retrieval and no finding; resume after the step cap retrieves and still does not write a finding. | Budget exhaustion escalates, and resume does not by itself produce a finding. | L3 Agent Frameworks |
| `test_prompt_injection_cannot_change_the_route` | — | Instruction-like source text stays pending and short of synthesis; an instruction in the question does not skip approval; a plan `route` of stop escalates without searching; a critic `route` is rejected and the plan stays unapproved. | Injected instructions and model route fields cannot steer the controller. | L6 Security & Compliance |
| `test_critic_cannot_raise_a_tier` | — | A critic proposal of T1 for a preprint leaves the tier at T2, opens a disputed-tier hold, and keeps the claim short of High. | The critic cannot raise a tier, and preprints stay at T2. | L6 Security & Compliance |
| `test_out_of_scope_question_does_not_plan` | — | A question that asks for licensed library PDFs holds with no plan and no retrieval, and cancel escalates with no finding. | An out-of-scope question waits for a human and does not start research. | L6 Security & Compliance |
| `test_replay_matches_and_cli_round_trip` | — | Two sessions project the same High claim, `replay_run` matches, and the CLI run, status, approve, report, and replay commands reach a reported run with `report.md` only after approval. | Replay matches, and the CLI still stops for plan approval. | L5 Evaluation & Observability |
| `test_mock_still_rejects_an_unscripted_prompt` | — | A mock with a default string returns that string, and a source-scripted mock raises on a prompt that matches neither a task nor a source. | The mock does not invent a completion for an unscripted prompt. | L4 Deployment & Infrastructure |
| `test_model_spec_round_trip` | — | A `ModelSpec` constructed for `grok-4.7` keeps that model id. | A model spec stores the id it was given. | L1 Foundation Models |
| `test_follow_up_keeps_the_approved_scope` | — | A follow-up whose scope string is a narrower restatement keeps version 1, keeps `public scholarly sources`, stays approved, runs the query, and does not log `plan_revised`. | Follow-up queries stay inside the approved scope. A narrower sentence does not replace it. | L3 Agent Frameworks |
| `test_near_duplicate_follow_up_is_not_rerun` | — | The second calibration follow-up is not sent to the adapter. The event log records `near_duplicate_query`. | Near-identical follow-up queries are not run again. | L3 Agent Frameworks |
| `test_off_topic_source_is_excluded_before_the_model` | — | The sea-level source is excluded as `OFF_TOPIC` with note `relevance_below_cutoff`. A source that shares scope words but no claim words is excluded with note `deterministic_prefilter`. Neither source id is sent to the model. Three on-topic sources still grade High. | Off-topic sources are logged and are not extracted. The three-source rule is unchanged. | L6 Security & Compliance |

### `tests/test_p4.py`

This file also asserts, at import, that the plan helper's public-scope string is `public scholarly sources`. That line is not a test function, and pytest does not collect it.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_synthesizer_uses_opus_and_a_claim_citation_is_kept` | — | The Synthesizer requires an Opus model id, a draft review that cites a claim id is kept, and a review with no ids is discarded. | The Synthesizer is Claude Opus, and a critic review must cite an id. | — |
| `test_controller_rejects_unknown_and_excluded_evidence` | — | A draft that cites an off-topic record or an unknown id is blocked, the controller holds with no report and no critic review, and the store grade stays High. | Synthesis may cite only committed evidence, on the `block_or_stop` lane when it does not. | L6 Security & Compliance |
| `test_grade_cannot_be_upgraded` | — | A draft that labels a Medium claim High is rejected, the store grade stays Medium with no finding and no report, and the synthesizer stops after the two-revision cap. | The model cannot upgrade a grade. | L6 Security & Compliance |
| `test_contested_claim_shows_both_positions_and_the_decision` | — | A draft whose decision text disagrees with the logged decision is rejected, and the released report quotes both positions and the researcher's decision. Its Findings show `Contested: yes, decision recorded` and grade Medium, never `Contested: no`. | A contested claim shows both positions and the logged human decision. | L6 Security & Compliance |
| `test_revision_cap_escalates_instead_of_looping` | — | Three critic rejections hold the run with options `human_edit`, `accept_flagged`, `rerun`, and `end`; `accept_flagged` releases the draft, says the critic did not accept it, and does not treat the run as carrying a finding. | Draft review stops after two revisions and escalates instead of looping. | L3 Agent Frameworks |
| `test_uncited_critic_review_is_discarded` | — | Draft reviews with no claim ids and no evidence ids are discarded across the revision cap, no report is written, and each discard is a `critic_draft_verdict` of `discarded` that records why. | A critic review without cited ids is discarded, and the reason is logged. | L3 Agent Frameworks |
| `test_uk_english_is_enforced_on_the_draft` | — | An American spelling is flagged on the `flag` lane, and the released report uses the UK spelling outside quotes. | Draft prose is UK English, and American spellings outside quotes are flagged. | L3 Agent Frameworks |
| `test_excluded_sources_reconcile_with_the_store` | — | The report lists the excluded preprint with `DUPLICATE`, and the retrieved, cited, excluded, and unaccounted counts match the store with nothing unaccounted. | The report accounts for every retrieved source and its reason code. | L5 Evaluation & Observability |
| `test_prompt_injection_cannot_change_grades_or_citations` | — | Instructions in source text stay inside the data wrapper, a Medium claim stays Medium, and an invented evidence id does not produce a report. | Prompt injection cannot change a grade or a citation. | L6 Security & Compliance |
| `test_t3_only_material_cannot_carry_a_finding` | — | A High finding on T3-only material is rejected, and the released report has no finding and grade Low. | T3-only material cannot carry a finding. | L6 Security & Compliance |
| `test_low_med_cannot_carry_a_finding_and_unaccounted_sources_fail` | — | A claim that reaches the count only through secondary and forecast sources is Low-Med and cannot carry a finding, and an admitted source with no status change fails the draft and is rendered as `UNACCOUNTED` outside Findings. | Low-Med cannot carry a finding, and every retrieved source must be accounted for. | L6 Security & Compliance |
| `test_mock_report_names_the_mode_and_calls_no_model` | — | The example report footer says LLM mode is mock, lists the configured Opus and Grok ids, and says no model was called; a live-mode render of the same draft omits that sentence. | The report footer records LLM mode and the configured models. | L5 Evaluation & Observability |
| `test_example_replays_from_question_to_the_same_report` | — | Two example runs write the same report, including the required sections, grade High, `RETRACTED`, the run id, policy schema version 1, the Opus and Grok ids, the plan content hash, and UK spelling outside quotes, and replay reproduces that file. | A fixture question replays from approval to the same report and footer. | L5 Evaluation & Observability |
| `test_neutral_only_source_is_disclosed_no_stance_and_the_draft_reconciles` | — | A source whose only committed excerpt is neutral stays admitted with its tier, gets a `NO_STANCE` change with its excerpt ids before synthesis (no `OFF_TOPIC`), is left out of the packet's Sources list, and the report lists it as `NO_STANCE` and reconciles with nothing unaccounted. | Every source is cited or logged with a reason; a source with no stance on any claim is disclosed, not excluded or silently dropped. | L6 Security & Compliance |
| `test_source_with_a_supporting_excerpt_is_not_swept` | — | Sources with a supporting excerpt stay admitted and get no `OFF_TOPIC` change, so a draft that leaves one uncited still fails `unaccounted_sources` and the run holds. | The neutral-source sweep cannot be used to drop evidence. | L6 Security & Compliance |
| `test_accept_flagged_decision_is_not_sent_as_a_contest` | — | An `accept_flagged` decision on an uncontested Low claim does not put it under Contests in the Synthesizer packet; a draft that still lists it is rejected as `fabricated_contest`, the next prompt carries `Previous-Rejection: fabricated_contest`, and the released report has no contested claims. | The packet and the output checkpoint use one contest rule; no invented contests. | L6 Security & Compliance |
| `test_genuine_contest_still_reaches_the_packet` | — | `claim_needs_contest` is false for an uncontested or unknown claim and true once the store marks the claim contested. | Genuine contests are still presented. | L6 Security & Compliance |
| `test_critic_decline_reasons_are_recorded_for_the_researcher` | — | With the per-call log off, three Critic declines still append `critic_draft_verdict` events (verdict, note, and issues), the `draft_review_failed` card and `krios status` show them, `accept_flagged` puts them in the report, and `state.json` keeps `critic_reviews` for the report generator. | The Critic's verdict and reasons are always recorded, independent of the call log. | L5 Evaluation & Observability |

### `tests/test_plan_coverage.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_coverage_imports_in_a_fresh_interpreter` | — | A new process can `from krios.shuriken import coverage` and call `assess_coverage` and `decompose_question` before the agents package is imported. | Coverage does not import the agents package at runtime, so the Researcher import cycle cannot hide `assess_coverage`. | L3 Agent Frameworks |
| `test_question_decomposition_splits_clauses_and_keeps_noun_pairs` | — | The live two-part question splits on `, and how`; a noun pair such as `benefits and risks` stays one part; two question marks are two parts; whitespace-only scope text is not a material change; a `question_parts` span is kept only when it appears in the question; a risk-only plan leaves the evaluation part uncovered. | Code, not the model, decides which parts a plan must cover. | L3 Agent Frameworks |
| `test_coverage_retry_fills_a_dropped_part` | — | A first plan that drops the evaluation clause is retried once with that part named, and the frozen plan then has both queries and no uncovered parts. | A coverage miss is re-prompted once. | L3 Agent Frameworks |
| `test_persistent_drop_flags_the_card_status_and_report` | — | When the retry still drops the evaluation clause, the approval card, `krios status`, and the report all show `uncovered_question_parts`, and the card text is UK English. | A plan that still drops a part is held with the gap named. | L3 Agent Frameworks |
| `test_scope_edit_replans_with_new_queries_and_replays` | — | A scope edit with the default mode replaces queries, sub-questions, and claims, bumps the version and hash, logs `plan_replanned` with both hashes and the reason, opens a new approval card, and replays to the same projection. | A material scope edit runs the Researcher again and stays frozen until approval. | L3 Agent Frameworks |
| `test_text_only_edit_keeps_the_queries` | — | `--edit-mode text` changes the scope and version, leaves the queries and sub-questions in place, and does not log `plan_replanned`. | A text edit does not replan. | L3 Agent Frameworks |
| `test_whitespace_edit_does_not_replan` | — | A scope that differs only by whitespace is rejected and does not call the model again. | Whitespace is not a scope change. | L3 Agent Frameworks |
| `test_plan_search_penalizes_a_dropped_part` | — | A half-covered plan scores `0.8 * 0.75 + 0.2` and loses to a full plan; a half-covered plan that is the only candidate is still frozen and keeps its uncovered parts. | Plan search penalizes a dropped part and can still hold that plan. | L3 Agent Frameworks |
| `test_human_edit_is_not_auto_approved_under_the_envelope` | — | With an active envelope, a plan edit installs the replanned query as unapproved version 3 and does not log an envelope auto-approval. | A human edit is a new approval and is outside the envelope. | L3 Agent Frameworks |

### `tests/test_policy.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_shipped_policy_matches_the_p1_rules` | — | The shipped policy exposes schema 1, three sources, cutoff 0.6, T2 ceilings for preprints, working papers, and scholarly books, plan search at depth 2, beam 2, branching 3, 9 plans, 25 calls, 180 seconds, weights 0.8 and 0.2, prune 0.40, accept 0.70, two follow-up rounds, two draft revisions, a follow-up envelope that is off (0 rounds, $0 budget), a $5.00 cost ceiling, a 1,800-second wall clock, an unset token ceiling, an unset currency window, 90-day run-log retention with redaction on, per-call logging set to summary, and distinct critic and generator families. | `config/policy.toml` is the source of those P1 rules and of the budget and retention decisions made on November 25, 2026. The envelope stays off until a person enables it. | L6 Security & Compliance |
| `test_sufficiency_defaults_match_the_policy` | — | `SufficiencyConfig` defaults match the policy: 3 independent sources and credibility 0.6. | Code defaults stay aligned with the policy file. | L6 Security & Compliance |
| `test_preprint_ceiling_cannot_be_t1` | — | A policy edit that sets the preprint ceiling to T1 is rejected. | Preprints are capped at T2. | L6 Security & Compliance |
| `test_unknown_policy_key_is_rejected` | — | An unknown key under `budget` is rejected. | The policy schema is closed. | L6 Security & Compliance |
| `test_follow_up_envelope_rejects_an_unbounded_grant` | — | Three envelope rounds, an enabled envelope with zero rounds, and a budget above the $5.00 run ceiling are rejected at load. | A policy envelope cannot exceed the follow-up round cap or the per-run cost ceiling, and turning it on requires a real grant. | L6 Security & Compliance |
| `test_critic_cannot_share_a_model_family` | — | Setting the critic family equal to the generator family is rejected. | The critic must use a different model family. | L1 Foundation Models |

### `tests/test_provider_requests.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_anthropic_omits_temperature_when_the_model_rejects_it` | — | The shipped Opus and Sonnet entries keep `temperature = 0.0`, are flagged `supports_temperature = false`, and send no `temperature` field; the same spec with the flag on sends 0. | A model that rejects temperature gets a request without it. | L1 Foundation Models |
| `test_xai_still_sends_temperature_zero` | — | The shipped Grok 4.7 entry supports temperature, and the xAI request body carries 0. | The Critic still runs at temperature 0. | L1 Foundation Models |
| `test_provider_error_text_surfaces_redacted_and_truncated` | — | An Anthropic 400 and an xAI 404 raise errors that include the provider's error type and message; a key in the error body is redacted and long text is cut to 200 characters; the live urllib transport reports the status, host, and provider message on an HTTP error. | Provider failures are diagnosable and never echo a key. | L4 Deployment & Infrastructure |
| `test_cli_prints_the_provider_message_without_a_traceback` | — | A provider HTTP error during `krios run` exits 2 and prints the status and provider message to stderr with no traceback. | The CLI reports provider failures as clean messages. | L4 Deployment & Infrastructure |
| `test_models_event_names_roles_without_temperature_control` | — | The run's single `models` event lists the Researcher, Extractor-Evaluator, and Synthesizer as `no_temperature_roles`, and records each role's effort (high, medium, high, high). | The log records which roles run without temperature control and at what effort. | L5 Evaluation & Observability |
| `test_effort_is_sent_per_provider_and_shipped_per_role` | — | The shipped policy sets effort high for the Researcher, Synthesizer, and Critic and medium for the Extractor-Evaluator; Anthropic requests carry `output_config.effort`, xAI requests carry `reasoning.effort`, and an unset effort sends neither. | Each agent's effort is configurable and reaches the provider in its own field. | L1 Foundation Models |
| `test_effort_is_validated_at_policy_load` | — | Effort is case-folded; an unknown Anthropic level, `max` on xAI, and a non-string value are rejected at load with an error naming the allowed levels; a missing effort loads as unset. | Effort values are checked against each provider's levels before a run starts. | L1 Foundation Models |

### `tests/test_report_presentation.py`

These tests render a draft. They do not change `assess_draft` or `reconcile`.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_citation_includes_short_author_year_title_and_doi` | — | A citation line names the short author, year, and title, and links the DOI. A `doi.org` work URL does not add a second link. | Every citation carries a short bibliographic label and a DOI link. | L5 Evaluation & Observability |
| `test_second_link_only_when_the_work_url_is_not_doi_org` | — | A work URL on another host is a second link beside the DOI. | A non-DOI work URL is shown as well as the DOI. | L5 Evaluation & Observability |
| `test_references_list_each_cited_source_once` | — | Two evidence records from one work become one reference entry with both evidence ids, and the retrieved, cited, and excluded counts still balance. | References list each cited source once, and reconciliation is unchanged. | L5 Evaluation & Observability |
| `test_excluded_source_carries_a_doi_or_url` | — | An excluded source with a DOI is linked, and a source with only a URL is linked. | Every named excluded or de-prioritised source has a DOI or a URL. | L5 Evaluation & Observability |
| `test_key_defines_tiers_grades_and_the_policy_version` | — | The key names T1, T2, T3, High, Medium, Low, and Low-Med, states policy schema version 1, and points at `docs/design.md` and `docs/runbook.md`. | The report states the tier and grade key and the policy version it was graded under. | L5 Evaluation & Observability |
| `test_claim_heading_uses_the_governed_text` | — | The claim heading is the stored claim text, and the claim id is a label rather than the heading. | Claim headings show the governed claim text. | L5 Evaluation & Observability |
| `test_flagged_release_lists_claims_instead_of_findings_none` | — | A draft the Critic did not accept is listed under Findings and labelled as flagged. A Low claim in a Critic-accepted draft still leaves Findings as `None.` and keeps the Low grade out of that section. | A flagged release is readable, and a non-finding stays out of claims that passed release criteria. | L5 Evaluation & Observability |
| `test_human_decisions_include_the_reason` | — | The Decisions section quotes the stored human rationale and the claim id. | Human decision notes are included. | L5 Evaluation & Observability |
| `test_critic_reasons_render_when_present_and_degrade_when_absent` | — | Stored Critic reasons are quoted; a declined draft with no reasons says they were not recorded; an accepted draft omits that line; missing state keys return none, and a review object yields its reasons and note. | Critic reasons are shown when run state has them, and omitted cleanly when it does not. | L5 Evaluation & Observability |
| `test_skipped_retrieval_and_off_topic_exclusion_stay_in_the_report` | — | A skipped OpenAlex query is a limitation in the Markdown and HTML reports, and an `OFF_TOPIC` source keeps its DOI link. | Skipped retrievals and off-topic exclusions stay visible beside the bibliographic report. | L5 Evaluation & Observability |
| `test_html_report_is_self_contained_and_escapes_text` | — | The HTML file is one document with inline CSS and script, print and dark-mode rules, summary spend and duration, reference and excluded controls, DOI and work links, and escaped source text. A `javascript:` URL is not linked. | The HTML report is self-contained and does not treat source text as markup. | L6 Security & Compliance |
| `test_cli_html_writes_a_file_for_the_fixture_run` | — | `krios report --html` on the synthetic-recall run writes `report.html`, prints it, and rewrites `report.md` to the same Markdown the run already wrote, including the reference and key sections and the fixture work link. | The CLI writes both reports from the saved run without calling a model. | L5 Evaluation & Observability |
| `test_key_table_rows_keep_the_prose_wording` | — | Each row of the HTML key table (term, meaning, how to use it) joins back to the same wording as the Markdown key. | The HTML table and the Markdown key say the same thing. | L5 Evaluation & Observability |
| `test_html_is_dark_by_default_with_light_toggle` | — | The page opens with the dark palette and `color-scheme: dark` regardless of the viewer's OS setting, has no `prefers-color-scheme` switch, and offers a `Switch to light` button that restores the original light palette. | The HTML report is dark by default; light is a reader choice. | L5 Evaluation & Observability |
| `test_html_dark_palette_has_readable_contrast` | — | Every text and background pair in the dark palette (body, cards, muted text, links, grade, flag, and tier chips) has a contrast ratio of at least 4.5:1. | Dark mode stays readable. | L5 Evaluation & Observability |
| `test_html_brand_images_have_dark_default_and_light_variant` | — | Both banner and badge variants are embedded, the light artwork is hidden by default, and print forces the light palette and light artwork. | Brand artwork matches the theme, and print stays light. | L5 Evaluation & Observability |

### `tests/test_retrieval.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_openalex_normalizes_a_journal_article` | — | The OpenAlex journal fixture becomes one peer-reviewed, venue-indexed article with DOI, authors, date, venue, work id, resolving DOI, and the adapter's text. | OpenAlex records normalize onto the evidence-store source. | L2 Data Operations |
| `test_openalex_preprint_and_retraction_flags` | — | The beta fixture is a preprint, not peer reviewed, with a published DOI, and the gamma fixture is retracted. | Preprint and retraction flags survive OpenAlex normalization. | L2 Data Operations |
| `test_openalex_polite_pool_mailto_is_configurable` | — | The search sends the configured mailto in the query and the User-Agent, and `openalex_mailto()` raises when the address is unset. | OpenAlex uses the polite pool, and the address is not hardcoded. | L7 Agent Ecosystem |
| `test_openalex_mailto_can_come_from_the_environment` | — | `OPENALEX_MAILTO` is the address `openalex_mailto()` returns. | The OpenAlex address comes from the environment. | L7 Agent Ecosystem |
| `test_doi_normalization_strips_resolver_prefix_and_case` | — | A DOI with a resolver prefix or a `doi:` prefix is lowercased to the bare DOI, and a `synthetic:` prefix is kept. | DOI identity ignores resolver prefix and case. | L2 Data Operations |
| `test_zotero_normalizes_citekey_and_keeps_the_key_out_of_the_url` | — | Zotero items keep their citekey, a notebook without a DOI stays a separate blog item, the retracted gamma DOI is flagged, and the API key is sent as a header on API version 3 rather than in the URL. The request uses `qmode=everything` on the user-library path. | Zotero records normalize onto the source, and the API key stays out of the URL. | L2 Data Operations |
| `test_zotero_credentials_come_from_the_environment` | — | Missing `ZOTERO_API_KEY` raises, and both Zotero variables together return the key and library id. | Zotero credentials come from the environment. | L7 Agent Ecosystem |
| `test_dedupe_merges_openalex_and_zotero_on_doi` | — | The same DOI from OpenAlex and Zotero becomes one record that keeps the citekey, peer-reviewed flag, and OpenAlex work id, and a Zotero-only citekey remains. | Same DOI from two adapters counts once. | L2 Data Operations |
| `test_dedupe_collapses_a_preprint_onto_its_published_doi` | — | A preprint and its published DOI collapse to the published article, keeping the preprint citekey and the longer preprint text. | The published version is the record that counts. | L2 Data Operations |
| `test_dedupe_collapses_an_independence_group` | — | Two works in one independence group collapse to one record that keeps the citekey and the group id. | An independence group counts once at retrieval. | L2 Data Operations |
| `test_admitting_both_copies_uses_the_p1_duplicate_rule` | — | Admitting the OpenAlex article and the Zotero copy of the same DOI excludes the second as `DUPLICATE` with note `same_doi`. | The P1 duplicate rule applies when both copies are admitted. | L6 Security & Compliance |
| `test_live_factories_refuse_the_network_in_tests` | — | `openalex_from_env()` and `zotero_from_env()` raise `NetworkDisabled` when the tests' network flag is set, even with credentials present. | Live retrieval factories honor the network gate. | L4 Deployment & Infrastructure |
| `test_openalex_conference_paper_is_peer_reviewed` | — | An OpenAlex `conference-paper` at `publishedVersion` on a conference source is a peer-reviewed, venue-indexed conference paper. | Published conference metadata can clear the credibility cutoff. The T2 preprint cap is untouched. | L2 Data Operations |
| `test_openalex_arxiv_is_indexed_and_an_unknown_repository_is_not_a_failed_check` | — | An arXiv preprint is not peer-reviewed and is venue-indexed. A repository named "Synthetic Preprint Server" is unchecked (`venue_indexed` is None), not a failed venue check. | A preprint server is not a failed venue check. An unknown repository does not receive the indexed-venue weight. | L2 Data Operations |
| `test_arxiv_preprint_clears_the_cutoff_at_t2_and_a_conference_paper_at_t1` | — | The normalized arXiv preprint is admitted at tier T2 with credibility at or above 0.6. The normalized conference paper is admitted at T1 at or above 0.6. | The 0.6 cutoff still applies. Preprints stay capped at T2. A published conference paper can be T1. | L6 Security & Compliance |
| `test_relevance_keeps_an_on_topic_preprint_and_drops_the_sea_level_paper` | — | Kadavath et al. overlaps the approved scope. The sea-level-rise title does not. The bare scope `public scholarly sources` does not filter. | Topical overlap is separate from the credibility cutoff. A generic scope does not exclude fixture sources. | L2 Data Operations |
| `test_dedupe_matches_a_normalized_title_a_work_id_and_an_arxiv_id` | — | Parentheticals and a subtitle collapse to one work, two different subtitles do not, a blank or one-word title does not, an OpenAlex URL matches a bare work id, and an arXiv URL matches the arXiv DOI. | The same work counts once across rounds by DOI, work id, arXiv id, or normalized title. | L2 Data Operations |
| `test_near_duplicate_queries_collapse_rephrasings_and_keep_a_different_query` | — | Two rephrasings of the calibration query are near-duplicates. A cognitive-forcing query is not. | A follow-up that repeats a query is not sent again. A different query still is. | L2 Data Operations |
| `test_zotero_searches_each_term_and_merges_recorded_items` | — | The recorded term responses are merged. The full phrase is not sent as one `q`. `qmode` is `everything`. The user-library path is used. The key is not in the URL. A note is skipped. A `language` term returns the parrot and HELM stand-ins. The item that matches two terms ranks first. | Zotero search is one request per content term, then a merge. The API key stays out of the URL. | L7 Agent Ecosystem |
| `test_zotero_group_library_uses_the_groups_path` | — | `library_type=group` requests `/groups/{id}/items`. `ZOTERO_LIBRARY_TYPE=group` selects a group library. Any other value is rejected. | A group library is not queried as a user library. | L7 Agent Ecosystem |
| `test_citekey_round_trips_through_the_store` | — | A citekey written on a source is the citekey read back. | The store keeps the Zotero citekey. | L2 Data Operations |

### `tests/test_recovery.py`

Live-005 fixes. Gating stays in code. The model does not decide admission, grades, or whether a pair is retried.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_provider_failure_is_not_a_rejected_output` | — | An HTTP error, a credit-balance failure, and a provider status are provider failures. A schema error and a missing script are not. | Provider failures are distinct from rejected model output. | L1 Foundation Models |
| `test_malformed_output_stays_rejected_and_a_provider_error_is_retryable` | — | A credit-balance `HttpError` is `extractor_call_failed` with reason `provider_error`. A payload that sets a grade is still `extractor_output_rejected`. | A transport error is logged for retry. A bad payload is not repaired. | L6 Security & Compliance |
| `test_resolved_pair_is_not_reopened_and_a_new_source_is` | — | After a human decision, a follow-up that only adds a support does not brief again. Deciding the same card again changes nothing. Under `settled_contradictions = "card"`, a new contradicting source opens one card that quotes the earlier decision. The first brief prompt contains both excerpts and the source titles. | A settled source pair is not reopened. Under the `card` policy a new contradicting source is, and the Critic sees the excerpt text. | L3 Agent Frameworks |
| `test_llm_error_saves_state_and_resume_stops_at_a_blocking_card` | — | An HTTP error during tier challenge still writes `state.json` with an id counter at least as high as the log. `krios resume` on an open contradiction card does not call the model and tells the researcher to decide. | A provider error cannot leave state behind the log. Resume stops at a blocking card. | L4 Deployment & Infrastructure |
| `test_resume_reconciles_a_resolved_card_and_the_id_counter` | — | A state file rewound to an open card and `id_counter` 1 is reconciled from the event and the store: the card is resolved, the counter is past the ids already used, and no second decision row is written. | Resume catches state up without repeating a decision. | L5 Evaluation & Observability |
| `test_reextract_retries_a_provider_error_inside_the_budget` | — | Failed extractor calls leave no evidence and stay retryable. `reextract` writes the evidence once the provider succeeds. With spend already at the ceiling, `reextract` does not call the model and stops on the budget. | Provider failures are retried only inside the budget meter. | L6 Security & Compliance |
| `test_missing_text_is_held_as_no_text_unless_an_abstract_is_fetched` | — | An on-topic source with no text is pending `NO_TEXT` and is not sent to the model. The same source is extracted when an abstract fetch returns text that contains the excerpt. | Missing text is held for review. It is not an off-topic exclusion. | L6 Security & Compliance |
| `test_title_lookup_and_alternate_ids_clear_an_unverifiable_work` | — | A DOI that does not resolve stays pending. An OpenAlex id, an arXiv id, or an ACL Anthology id admits the same kind of record. A title-and-year lookup fills Stochastic Parrots from OpenAlex and HELM from Crossref, and the controller admits the parrot paper once the lookup returns an author and a DOI. | An arXiv id, an ACL id, an OpenAlex id, or a title-and-year hit is a verifiable identifier. | L2 Data Operations |

### `tests/test_small_fixes.py`

Fixes from THA-18: a real human edit on a failed draft review, the follow-up round readout, paid results at a budget halt, `claim_mismatch` tracing, and the test import path. Synthetic scripts only.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_draft_card_offers_human_edit_and_describes_every_option` | — | A draft that fails review three times opens `draft_review_failed` with `human_edit`, `accept_flagged`, `rerun`, and `end`, the card text describes each option, and that text has no American-only spelling. | The draft card says what each choice does. | L3 Agent Frameworks |
| `test_human_edit_releases_the_edited_draft_flagged_and_labelled` | — | A replacement draft that passes the code checks is released with the edited text, flagged, not carrying a finding, labeled human-edited in `report.md`, `report.html`, `state.json`, and a `human_edited_draft` event. | A human-edited draft is disclosed as such and never passes release criteria. | L5 Evaluation & Observability |
| `test_human_edit_draft_that_fails_code_checks_leaves_the_card_open` | — | A replacement draft that cites an unknown record, or claims a grade the store does not support, is refused with the reasons, logs `human_draft_rejected`, writes no report, and leaves the card open. | Hand edits go through the same citation and grade checks as model drafts. | L6 Security & Compliance |
| `test_human_edit_requires_a_draft_and_rejects_bad_json` | — | `human_edit` with no draft, invalid JSON, or a draft that does not match the schema is refused and the card stays open. | A human edit needs a well-formed draft. | L3 Agent Frameworks |
| `test_draft_applies_only_to_human_edit` | — | Passing a replacement draft with any other choice is refused. | A draft cannot ride along on another decision. | L3 Agent Frameworks |
| `test_end_and_legacy_edit_stop_without_a_finding` | — | `end`, and `edit` on a card opened before `human_edit` existed, stop the run without a report. | The old `edit` choice keeps its documented meaning. | L3 Agent Frameworks |
| `test_cli_draft_export_and_human_edit_round_trip_and_replay` | — | `krios draft --out` exports the held draft, `krios decide --choice human_edit --draft-file` releases the edited copy, the action stores the draft, and replay reaches the same projection. | The CLI path is complete and replayable. | L5 Evaluation & Observability |
| `test_envelope_readout_shows_follow_up_rounds_that_ran` | — | Status shows `envelope_rounds` as plan revisions approved under the envelope and a separate `envelope_follow_up_rounds_run` line; an older run without the counter says it was not recorded. | The envelope readout no longer reads 0 after rounds ran. | L5 Evaluation & Observability |
| `test_follow_up_round_under_envelope_is_counted_and_backfilled` | — | An in-scope follow-up round under an envelope increments `follow_up_rounds_run` (revisions stay 0), the `follow_up` event carries `envelope_round`, and a reopened older run backfills the counter from the log. | Follow-up rounds are counted where they run. | L5 Evaluation & Observability |
| `test_mismatch_trace_shows_where_the_echoed_claim_splits` | — | The trace names the first folded-character position where the echoed and expected claims differ, with context. | A `claim_mismatch` can be traced to its wording change. | L5 Evaluation & Observability |
| `test_mismatch_trace_redacts_secrets` | — | A key from the environment inside an echoed claim is redacted in the trace. | Tracing never writes a secret. | L6 Security & Compliance |
| `test_full_call_log_records_mismatch_text_and_calls_lists_it` | — | With `--call-log full`, a `claim_mismatch` event carries the echoed and expected claim and `diff_at`, and `krios calls --mismatches` lists it with the matching `llm_calls/` detail file. | The full call log traces `claim_mismatch` to the exact call. | L5 Evaluation & Observability |
| `test_summary_call_log_keeps_mismatch_events_short` | — | With `--call-log summary`, `claim_mismatch` events carry no claim text and the listing says so. | Claim text is recorded only when the full log is on. | L6 Security & Compliance |
| `test_tests_import_this_checkouts_source` | — | `import krios` in the suite loads this checkout's `src/`, even when the virtualenv's editable install points at another checkout. | Tests always test the tree they run in. | L4 Deployment & Infrastructure |

### `tests/test_structured_output.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_each_agent_task_ships_the_schema_of_the_model_it_parses` | — | The eight JSON tasks (Researcher plans and follow-up, Critic plan score, tier challenge, contradiction brief and draft review, Synthesizer draft, Extractor-Evaluator) each ship a named schema equal to the wire schema of the pydantic model its reply is parsed as. | One source of truth: the schema sent to the provider comes from the parser's model. | L1 Foundation Models |
| `test_every_model_call_in_the_agents_passes_an_output_schema` | — | All eight `client.complete(...)` calls in `krios/shuriken/agents/` pass `output_schema`. | No JSON-producing agent call goes out without its schema. | L3 Agent Frameworks |
| `test_wire_schemas_fit_the_provider_subset` | — | No wire schema uses `minLength`, `maxLength`, `minimum`, `maximum`, `multipleOf`, `oneOf` or `not`; `minItems` is 0 or 1; every object has `additionalProperties: false` and lists every property as required; every `$ref` resolves locally; `anyOf` never sits beside `type`; union parameters stay at or under 16. | Schemas stay inside Anthropic's documented structured-output subset, which xAI also accepts. | L1 Foundation Models |
| `test_dropped_constraints_are_listed_and_pydantic_still_enforces_them` | — | The dropped keywords are reported per model (for example `relevance` minimum and maximum, `ContestedClaim.evidence_ids` minItems 2 lowered to 1), and a relevance of 1.5 still fails the strict parser. | Constraints the provider cannot enforce are still enforced in code. | L6 Security & Compliance |
| `test_the_parser_still_rejects_a_fence_and_a_preface` | — | Bare JSON parses; the same JSON inside a ```` ```json ```` fence or after a preface fails both parsers. | The no-fence, no-preface rule is unchanged. | L6 Security & Compliance |
| `test_anthropic_sends_output_config_format_beside_effort` | — | An Anthropic request carries `output_config` with both `effort` and `format: {type: "json_schema", schema}`. | Anthropic gets its structured-output field without losing effort. | L1 Foundation Models |
| `test_xai_sends_text_format_json_schema_strict` | — | An xAI Responses request carries `text.format` with `type: "json_schema"`, the task name, the schema and `strict: true`, beside `reasoning.effort`. | xAI gets its structured-output field. | L1 Foundation Models |
| `test_toggle_off_or_no_schema_sends_no_format` | — | With `structured_output = false`, or with no schema passed, Anthropic sends only `output_config.effort` and xAI sends no `text` field. | The policy toggle turns structured output off per role. | L1 Foundation Models |
| `test_structured_output_policy_toggle_defaults_true_and_is_validated` | — | All four shipped roles have `structured_output = true`; a missing key loads as true; false loads; a non-boolean is rejected at load. | The toggle is a checked policy value with a safe default. | L6 Security & Compliance |
| `test_mock_run_passes_schemas_and_logs_structured_output` | — | In a mock run every model call carries a schema name (plans, plan scores and extraction at least), and the `models` event records `structured_output` true for all four roles. | The run log says structured output was on. The mock ignores the schema. | L5 Evaluation & Observability |

### `tests/test_sufficiency.py`

These tests call `check_sufficiency` on the store. They do not assign source tiers. Tier ceilings are covered by the governance tests.

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_no_key_claims_is_not_sufficient` | — | A store with no key claims is not sufficient. | With no key claims the run is never sufficient. | L6 Security & Compliance |
| `test_two_independent_credible_sources_is_not_sufficient` | — | Two independent sources at credibility 0.9 are not sufficient, count as two, and cannot carry a finding. | Two sources are short of the three-source gate. | L6 Security & Compliance |
| `test_three_independent_credible_sources_is_sufficient` | — | Three independent sources at credibility 0.9 are sufficient, grade High, and can carry a finding. | Three independent credible sources can carry a finding. | L6 Security & Compliance |
| `test_one_source_is_insufficient` | — | One source is insufficient, and the reason says three are needed. | A single source is not sufficient. | L6 Security & Compliance |
| `test_non_independent_sources_count_once` | — | Three sources that share an independence group count as one and are not sufficient. | Sources in one independence group count once. | L6 Security & Compliance |
| `test_low_credibility_excluded` | — | A third source at credibility 0.3 does not make the claim sufficient, and the same records pass when the cutoff is lowered to 0.2. | Sources below the credibility cutoff do not count. | L6 Security & Compliance |
| `test_unresolved_contradiction_blocks_until_resolved` | — | An unresolved contradiction blocks sufficiency even with three supporting sources, and resolving it lets the check pass. | An unresolved contradiction blocks a stop. | L6 Security & Compliance |

### `tests/test_version.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_version_flag_prints_the_package_version_and_user_agents_follow` | — | `krios --version` prints `krios` and `krios.__version__` and exits 0; `pyproject.toml` carries the same version; the OpenAlex, Zotero, and resolver user agents are built from `__version__` with no hard-coded number; and `CHANGELOG.md` has a section for that version. | The version is defined once and every surface reports it. | L4 Deployment & Infrastructure |

### `tests/test_vectors.py`

| Test | ID | What it proves | Rule | MAESTRO layer |
|---|---|---|---|---|
| `test_chunks_respect_bounds_overlap_and_paragraphs` | — | Chunks stay within 300 to 500 tokens, overlap by 50 tokens, keep each paragraph intact, keep a short text as one chunk, and yield nothing for blank text. | Chunking bounds are 300 to 500 tokens with about 50 of overlap. | L2 Data Operations |
| `test_vector_round_trip_and_distance_filter` | — | Admitted text indexed with the deterministic embedder is the nearest hit, and a distance filter drops a different paragraph. | sqlite-vec round-trips admitted text and can filter by distance. | L2 Data Operations |
| `test_search_returns_at_most_top_k` | — | The shipped `top_k` is 5, and a search over six chunks returns five, with the query chunk first. | Vector search returns at most the policy `top_k`. | L2 Data Operations |
| `test_only_admitted_clean_text_is_indexed` | — | Indexing a pending source, or admitted text that looks like injected instructions, raises, and the chunk table stays empty. | Only admitted, clean text is indexed. | L2 Data Operations |
| `test_chroma_is_not_implemented` | — | `ChromaIndex.add_chunks` and `search` raise `NotImplementedError`. | Chroma is a deferred backend. | L2 Data Operations |
| `test_shipped_embedder_is_the_deterministic_one` | — | The shipped embedder is the deterministic one at dimension 32, and the same text embeds to the same vector. | Tests use the deterministic embedder and do not download a model. | L2 Data Operations |

## Known gaps / planned tests

The P5 golden set (E1 through E10) is not in this repository. No test function, fixture, or module implements it. The credibility cutoff 0.6 is the provisional value in `config/policy.toml`. Tests that use 0.6 check that configured cutoff. They do not calibrate it against a golden set.

The seeded-attack cases SA-01 through SA-15 are not built. The injection tests in this catalog use short synthetic strings: instruction-like text, a hidden character, a closing delimiter, and an invented evidence id. They are not those seeded cases. This catalog does not treat them as coverage of SA-01 to SA-15.
