# Reference

**What you'll learn:** every command and flag, the environment variables, the
policy settings a researcher is most likely to touch, the eleven reason codes,
and the terms used throughout this runbook.

## Commands

Run `krios --help` or `krios COMMAND --help` for the same information. The
version shown here is `krios 1.2.0`.

| Command | What it does |
|---|---|
| `krios run` | Plan a question and wait for approval |
| `krios approve-plan` | Approve the frozen plan and continue |
| `krios decide` | Resolve one decision card |
| `krios draft` | Print the held draft as JSON, to edit for `human_edit` |
| `krios resume` | Reconcile a run with its log and store, then continue until a blocking card |
| `krios reextract` | Retry extractor calls that failed because the provider or the transport failed |
| `krios stop` | Stop the run before the next step. No finding is written |
| `krios calls` | Show the per-call model log |
| `krios status` | Show the phase, plan, cards, and grades |
| `krios replay` | Replay a run and compare the projection |
| `krios report` | Print the Markdown report |
| `krios prune-logs` | Delete run logs older than `[run_log].retention_days` |

### Flags by command

**`krios run`**

| Flag | Meaning |
|---|---|
| `--question QUESTION` | Required. Your question |
| `--run-dir RUN_DIR` | Required. A new folder for this run |
| `--policy POLICY` | A policy file other than `config/policy.toml` |
| `--fixtures FIXTURES` | Mock mode: fixture sources (JSON) |
| `--scripts SCRIPTS` | Mock mode: scripted model replies (JSON). Required in mock mode |
| `--max-steps MAX_STEPS` | The step cap (default 20) |
| `--call-log {off,summary,full}` | Per-call model log. Defaults to `[run_log].call_log` (`summary`); `full` is recommended for live runs. The run remembers the setting for its later commands |
| `--openalex-mailto ADDRESS` | OpenAlex polite-pool email. Overrides `OPENALEX_MAILTO` and the policy value |

**`krios approve-plan`**

| Flag | Meaning |
|---|---|
| `--run-dir RUN_DIR` | Required |
| `--reason REASON` | Required |
| `--allow-follow-ups N` | Pre-approve up to N follow-up plan revisions inside a bounded envelope (0 opts out) |
| `--follow-up-budget USD` | Spend cap for follow-up work under the envelope |
| `--call-log`, `--openalex-mailto` | As for `krios run` |

**`krios decide`**

| Flag | Meaning |
|---|---|
| `--run-dir RUN_DIR`, `--card CARD`, `--choice CHOICE`, `--reason REASON` | Required |
| `--scope SCOPE` | The new scope, for `edit` on a plan card or `widen` on an insufficient-evidence card |
| `--edit-mode {text,replan}` | For a plan edit: `replan` (the default when the scope changes) runs the Researcher again; `text` only replaces the scope string |
| `--tier TIER` | For `reverse` on a disputed-tier card |
| `--allow-follow-ups N`, `--follow-up-budget USD` | Only with `--choice approve` on a plan card |
| `--draft-file FILE`, `--draft-text JSON` | Only with `--choice human_edit` on a draft-review card |
| `--call-log`, `--openalex-mailto` | As for `krios run` |

**Other commands**

| Command | Flags |
|---|---|
| `krios draft` | `--run-dir` (required); `--out FILE` writes the JSON to a file instead of the screen |
| `krios resume` | `--run-dir` (required); `--call-log`; `--openalex-mailto` |
| `krios reextract` | `--run-dir` (required); `--call-log`; `--openalex-mailto` |
| `krios stop` | `--run-dir` and `--reason` (both required) |
| `krios calls` | `--run-dir` (required); `--agent ROLE`; `--full`; `--mismatches` |
| `krios status` | `--run-dir` (required) |
| `krios replay` | `--run-dir` (required); `--dest DIR`; `--openalex-mailto` |
| `krios report` | `--run-dir` (required); `--html` also writes `report.html` and prints it |
| `krios prune-logs` | `--root DIR` (required; a run folder or a folder of runs); `--policy`; `--dry-run` |

## Card choices

| Card | Choices |
|---|---|
| `plan_approval` | `approve`, `edit`, `reject` |
| `ambiguous_or_out_of_scope` | `clarify`, `narrow`, `cancel` |
| `genuine_contradiction` | `record_decision` |
| `insufficient_evidence` | `accept_flagged`, `widen`, `drop` |
| `disputed_tier` | `confirm`, `reverse` |
| `budget_or_cap` | `end`, `resume` (or `end` only, when no plan reached the threshold) |
| `draft_review_failed` | `human_edit`, `accept_flagged`, `rerun`, `end` |
| `suspect_content` | `release`, `exclude` |
| `policy_or_privacy` | `remove`, `confirm_public` |
| `retraction_after_use` | `regrade` |

Details are in [When Shuriken stops and asks you](cards.md).

## Environment variables

None of these belong in the repository. Export them in your shell.

| Variable | What it's for |
|---|---|
| `KRIOS_LLM` | `live` builds a real, paid client. Any other value, or unset, uses the free mock |
| `ANTHROPIC_API_KEY` | Live Researcher, Extractor-Evaluator, and Synthesizer calls |
| `XAI_API_KEY` | Live Critic calls |
| `OPENALEX_MAILTO` | OpenAlex polite-pool email. Overrides `retrieval.openalex_mailto`; `--openalex-mailto` overrides both |
| `ZOTERO_API_KEY`, `ZOTERO_LIBRARY_ID` | Live Zotero search (read only) |
| `ZOTERO_LIBRARY_TYPE` | `user` (the default) or `group` |
| `KRIOS_NETWORK` | `disabled` refuses every live HTTP call. The tests set this |
| `KRIOS_POLICY` | Optional path to a policy file |

## Policy settings in `config/policy.toml`

The policy file is versioned with the code (`schema_version = 1`). Agents can't
change it; only the researcher edits it. These are the shipped values most
relevant to a new user.

| Setting | Shipped value | What it controls |
|---|---|---|
| `[budget] per_run_cost_ceiling_usd` | `5.0` | Estimated-cost ceiling per run, in US dollars |
| `[budget] wall_clock_seconds` | `1800` | Active work per run; waiting at a card doesn't count |
| `[sufficiency] min_independent_sources` | `3` | Independent T1/T2 supporting sources needed for High (provisional) |
| `[sufficiency] min_credibility` | `0.6` | Credibility a source needs to count (provisional) |
| `[credibility] cutoff` | `0.6` | Below this, a source is demoted to corroborative (provisional weights) |
| `[tiers] preprint_ceiling`, `working_paper_ceiling` | `"T2"` | Preprints and working papers can't reach T1 |
| `[loops] max_follow_up_rounds` | `2` | Targeted follow-up rounds per claim |
| `[loops] max_draft_revisions` | `2` | Draft revisions before a draft-review card |
| `[loops] follow_up_envelope` | `false` | Pre-approve follow-up revisions on every approval |
| `[loops] settled_contradictions` | `"qualify"` | A later, not materially new contradiction is attached as a qualifier |
| `[loops] decided_contradictions` | `"keep_contested"` | A recorded decision keeps the claim contested |
| `[retrieval] missing_adapter` | `"block"` | Refuse approval when the plan names a source that didn't load |
| `[retrieval] openalex_mailto` | `""` | OpenAlex email (leave empty; use the environment variable) |
| `[run_log] call_log` | `"summary"` | Default per-call model log |
| `[run_log] retention_days` | `90` | How long logs are kept before `prune-logs` removes them |
| `[run_log] redact` | `true` | Scrub keys, tokens, and email addresses from the run log |
| `[plan_search] max_plans`, `max_calls`, `max_seconds` | `9`, `25`, `180` | Bounds on plan search |

The `[chunking]` and `[embeddings]` blocks configure the chunking and vector
index code, which question runs don't use yet, so you can leave them alone.

Each `[models.*]` entry sets that role's model, `effort`, the 300-second
`request_timeout_seconds`, and the per-million-token prices the cost meter
uses. The Researcher and Synthesizer use `claude-opus-5-5`, the
Extractor-Evaluator uses `claude-sonnet-5-5`, and the Critic uses `grok-4.7`.

## The eleven reason codes

Every exclusion, demotion, or reversal is logged with one of these.

| Code | When it applies | Result |
|---|---|---|
| `RETRACTED` | The source is retracted | Excluded before tiering |
| `UNVERIFIABLE` | Not attributable, dated, or resolvable; the excerpt isn't at its locator; or an admitted source with no committed excerpt | Pending; not cited. Reverses automatically when the condition clears |
| `DUPLICATE` | Same DOI or work id, same independence group, or an earlier version of a work already held | Merged; counted once |
| `BELOW_CUTOFF` | Credibility below 0.6 | Demoted to corroborative |
| `OFF_TOPIC` | Judged irrelevant | Excluded from that claim |
| `NO_STANCE` | Every committed excerpt on the plan's claims is neutral | Stays admitted; not cited; listed so the accounting reconciles |
| `NO_TEXT` | Still no text after an abstract lookup | Pending, held for review; not counted as off-topic |
| `NOT_PUBLIC` | Licensed content | Excluded |
| `TIER3_ONLY` | The claim is supported only by T3 sources | Claim graded Low and flagged |
| `RESEARCHER_DECISION` | A human override | As you decided |
| `SUSPECT_CONTENT` | Text that looks like injected instructions, hidden characters, or an encoded payload | Quarantined as pending; the run continues without it |

## Glossary

- **Card (decision card).** A point where Shuriken stops and asks you. Answered
  with `krios decide` (or `krios approve-plan` for a plan).
- **Claim.** A statement the plan tests, with an id such as `claim-plan-1-0`.
- **Contested.** A claim with a contradiction between credible sources. A
  contested claim can't be High.
- **Corroborative.** A source that can support but never carry a claim, such as
  a T3 source or one below the credibility cutoff.
- **Envelope.** An optional, bounded pre-approval for follow-up plan revisions.
- **Evidence id.** The id of one excerpt, such as `id-0006`.
- **Flagged.** Shown with a visible label because the claim didn't pass release
  criteria.
- **Frozen plan.** The plan, hashed, that waits for your approval. It can't
  change without a new approval.
- **High.** Met the source-count rule: at least three independent, credible
  T1/T2 supporting sources and not contested. It doesn't mean strongly
  supported.
- **Independence group.** Sources that aren't independent of each other; they
  count once.
- **Mock mode.** Free, offline runs with scripted model replies.
- **Passed release criteria.** High and unflagged, in a draft the Critic
  accepted.
- **Replay.** Re-running the same question and decisions to confirm the
  governance results match.
- **Run folder (`--run-dir`).** Where a run keeps its state, logs, store, and
  report.
- **Tier.** T1, T2, or T3: what a source is allowed to do.

**Next:** [What's coming](roadmap.md).
