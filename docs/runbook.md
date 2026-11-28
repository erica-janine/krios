# KRIOS Shuriken runbook

Setup for a local checkout. Tests do not need the keys below. A live retrieval
or model call does.

> [!IMPORTANT]
> **Running KRIOS costs money**
>
> A live run (`KRIOS_LLM=live`) calls paid Anthropic and xAI APIs
> (`claude-opus-5-5`, `claude-sonnet-5-5`, and `grok-4.7`). You need
> funded API accounts on both providers, plus `ANTHROPIC_API_KEY` and
> `XAI_API_KEY`. A Claude Pro or Max plan, or a Grok/X subscription,
> does not cover API usage. The shipped per-run ceiling is
> `per_run_cost_ceiling_usd = 5.0`. Mock mode and `pytest` run free
> without keys. See the cost notice in the [README](../README.md).

## Python environment

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

The install pulls in `pydantic` and `sqlite-vec`. The optional local embedding
model is not installed by that command. To plug it in later:

```bash
pip install -e '.[embeddings]'
```

Then set `[embeddings].provider` in `config/policy.toml` to `sentence-transformers`.
The shipped default is the deterministic embedder, which does not download a model.

## Environment variables

Nothing in this file, and nothing in the repo, holds a secret. The clients
read the process environment when a live call is built. They do not fall back
to a hardcoded key.

| Variable | Used by | Required for |
|---|---|---|
| `ANTHROPIC_API_KEY` | Anthropic Messages API | Live Researcher, Synthesizer, and Extractor-Evaluator calls |
| `XAI_API_KEY` | xAI Responses API at `https://api.x.ai/v1` | Live Critic calls (`grok-4.7`) |
| `ZOTERO_API_KEY` | Zotero Web API v3 header `Zotero-API-Key` | Live Zotero search |
| `ZOTERO_LIBRARY_ID` | Zotero library path | Live Zotero search |
| `ZOTERO_LIBRARY_TYPE` | `user` (default) or `group` | Live Zotero search. `user` calls `/users/{id}`; `group` calls `/groups/{id}` |
| `OPENALEX_MAILTO` | OpenAlex polite pool (`mailto` query and User-Agent). Overrides `retrieval.openalex_mailto`. Overridden by `--openalex-mailto` | Live OpenAlex search when the policy value is empty |
| `KRIOS_LLM` | Provider factory | Set to `live` to construct a real client. Any other value, including unset, selects the mock |
| `KRIOS_NETWORK` | urllib transport | `disabled` refuses every live HTTP call. pytest sets this |
| `KRIOS_POLICY` | Policy loader | Optional path to a policy file. Defaults to `config/policy.toml` |

Model ids are not secrets. They live in `config/policy.toml` and can be
overridden there. The loader rejects a placeholder id and rejects a Critic
whose family matches the Researcher, Synthesizer, or Extractor-Evaluator.

Export the ones you need in the shell. Do not commit a `.env` file. `.env` is
gitignored, and the code does not load one on its own.

```bash
export ANTHROPIC_API_KEY="..."
export XAI_API_KEY="..."
export ZOTERO_API_KEY="..."
export ZOTERO_LIBRARY_ID="..."
export OPENALEX_MAILTO="you@example.com"
export KRIOS_LLM=live
```

The OpenAlex address can also live in the policy file as
`retrieval.openalex_mailto`, or be passed as `--openalex-mailto` on `krios
run`, `approve-plan`, `decide`, and `replay`. Precedence is the CLI flag, then
`OPENALEX_MAILTO`, then the policy value. The shipped policy leaves the value
empty. `config/openalex.example.toml` shows the placeholder `you@example.com`.
Do not commit a real address. The address is not written into the run log.

If OpenAlex or Zotero fails to load, the run logs `adapter_unavailable` with
the reason and continues with the adapter that did load. The Researcher is
told which adapters loaded. When the frozen plan still names one that did
not load, the approval card warns. With `missing_adapter = "block"` (the shipped
setting) `krios approve-plan` refuses until that source is configured or the
plan is rejected. `missing_adapter = "warn"` allows approval. A query that
cannot run is `retrieve_skipped` with a reason. It is not marked completed.
`krios status` lists skipped queries, and the report limitations section lists
them. Configuring the adapter and continuing the run retries a skipped query
while the run has not yet written a report. The same skip is not logged twice.

xAI requests send `store: false` so the provider is asked not to retain the
prompt for later retrieval.

## Running tests

```bash
pytest
```

pytest sets `KRIOS_NETWORK=disabled` and `KRIOS_LLM=mock` in `tests/conftest.py`.
Adapter tests replay JSON fixtures under `tests/fixtures/`. Those fixtures are
synthetic. The Extractor-Evaluator tests use `MockLLM`. No test calls OpenAlex,
Zotero, Anthropic, or xAI.

The suite includes the P1 governance gate G01–G24.

Every test function, the CI artifact names, and the release snapshots are in [testing.md](testing.md).

## Running a question

A question runs through plan approval, retrieval, extraction, the gate, and,
when the gate is ready, synthesis and a Markdown report. There is no web UI.
The run directory holds `state.json` (phase, plan, cards, and the decision
log), `events.jsonl` (the run log), `evidence.sqlite` (the store), and
`report.md` after a draft is released.

### Mock run

No keys and no network. The checked-in scenario is
[`examples/synthetic-recall`](../examples/synthetic-recall/README.md). Its
sources and model replies are synthetic. The scripts include the depth-2
planning round and the synthesis round.

```bash
krios run \
  --question "Does a synthetic practice improve recall?" \
  --run-dir runs/synthetic-recall \
  --fixtures examples/synthetic-recall/fixtures.json \
  --scripts examples/synthetic-recall/scripts.json
krios status --run-dir runs/synthetic-recall
krios approve-plan --run-dir runs/synthetic-recall --reason "Scope is right"
krios report --run-dir runs/synthetic-recall
krios report --run-dir runs/synthetic-recall --html
krios replay --run-dir runs/synthetic-recall
```

`krios run` asks the Researcher for a plan, freezes the accepted plan, and
stops. No adapter is called until `krios approve-plan` records approval.
Approval then retrieves the fixtures, extracts evidence, grades the claim,
and, when the gate is ready, asks the Synthesizer for a draft. The Critic
reviews that draft. A passing draft is written to `report.md` and the phase
becomes `reported`.

`krios status` prints the phase, the plan version and hash, open decision
cards, grades, and the report path. A `draft_review_failed` card includes
the Critic's verdict, reasons, and issues for each revision. It does not
advance the run. `krios report` prints the Markdown report and rewrites
`report.md`. It reads the saved draft and the store. It does not call a model.
`krios report --html` also writes `report.html` in the run directory and prints
that file. The HTML is one self-contained page (inline CSS and script, no
external assets) built from the same store data as the Markdown. Citation lines
carry a short author, year, and title, a DOI link when the source has a DOI,
and a second link when the work URL is not on `doi.org`. A References section
lists each cited source once. Excluded sources, including those logged
`OFF_TOPIC`, carry a DOI or URL. A short key defines T1/T2/T3 and
High/Medium/Low/Low-Med and names the policy schema version; the full
definitions are in [design.md](design.md#source-tiering-and-claim-grading)
and this runbook. Claim headings use the governed claim text, with the claim
id as a label. When a researcher releases a draft with `accept_flagged`,
Findings lists those claims and labels them as flagged. Human decision notes
are listed. Critic reasons come from `critic_reviews` when the Critic did not
accept the draft, and the report says they were not recorded when that list
has none. A search that did not run, including an adapter that failed to load,
is a limitation and is not counted as a completed search. `krios calls` prints
the per-call model log.

`krios replay` runs the same question and the same
decisions into a new directory and reports whether the governance projection
matches. The report text matches as well, because the run id is a hash of the
question and the clock and id sequence start from the same origin.

`--fixtures` is a JSON object keyed by adapter name (`openalex`, `zotero`).
Each value is a list of `{query, text, source}` rows. `--scripts` is a JSON
object with `tasks` and `sources`. Task keys match the `Task:` line in the
prompt (`plan:depth=1:parent=root`, `plan:depth=2:parent=<plan id>`,
`critic:plan`, `critic:tier:<source id>`, `critic:brief`,
`critic:draft`, `follow-up:round=1`, `synthesize:revision=0`,
`plan:replan`). Source keys
match the extractor `Source-Id`. Values may be JSON objects or JSON strings.
`plan:replan` is the task when a person edits the plan scope and the
Researcher plans again. `plan:depth=N:parent=ID:coverage-retry` is the one
retry when a plan drops part of a multi-part question. `plan:replan:coverage-retry`
is that retry during a scope edit.

With `KRIOS_LLM` unset or `mock`, `--scripts` is required and no model is
called. A mock run with no synthesis script stops at the ready-for-synthesis
handoff instead of inventing a draft.

The synthetic scenario leaves a non-blocking retraction card open. The report
still lists that source under excluded sources with `RETRACTED`. Resolve the
card if you want the queue clear:

```bash
krios decide --run-dir runs/synthetic-recall --card CARD --choice regrade \
  --reason "The synthetic retraction is already excluded"
```

Other cards use the options printed by `krios status`. A reason is required.
A contradiction card uses `--choice record_decision`. A draft that still
fails after two revisions opens `draft_review_failed` with `edit`,
`accept_flagged`, or `rerun`. The card lists each Critic review: the
verdict, the note, and any issues. Those fields are also in
`critic_draft_verdict` events and in `state.json` under `critic_reviews`.
`edit` ends the run without a finding.
`accept_flagged` releases the last draft that passed the code checks and
marks the Critic review as waived. `rerun` starts another capped review
cycle. A hold stays paused until that decision is logged.

A plan-approval card accepts `--choice edit --scope "..."`. When the scope
text changes by more than whitespace, the default is to replan: the
Researcher writes a new plan under that scope, the plan version and hash
change, and the run waits on a new approval card. The log event is
`plan_replanned`, with the previous hash, the new hash, and the reason.
`--edit-mode text` changes the scope wording and leaves the queries, claims,
and sub-questions as they are. `--edit-mode replan` is the same as the
default. The plan stays frozen until a person approves it. A follow-up
envelope does not approve that edit. Follow-up revisions still have to stay
inside the same scope or a narrower one.

```bash
krios decide --run-dir runs/example --card CARD --choice edit \
  --scope "public scholarly sources on risks and on how outputs are evaluated" \
  --reason "The question also asks how outputs are evaluated"
krios decide --run-dir runs/example --card CARD --choice edit --edit-mode text \
  --scope "public scholarly sources from 2020" \
  --reason "Keep the queries and narrow the years"
```

When the frozen plan leaves part of the question uncovered, `krios status`
prints `uncovered_question_parts` on the plan and on the approval card. The
report lists the same field under the approved plan. Approving that plan is
still allowed. The card is there so the gap is visible.

### Live run

Set `KRIOS_LLM=live` and export the keys in the table above. Omit `--scripts`
and `--fixtures`. The Researcher and the Synthesizer use the Opus id in
`config/policy.toml`. The Extractor-Evaluator uses the Sonnet id. The Critic
uses `grok-4.7`. OpenAlex and Zotero come from the environment.
`KRIOS_NETWORK=disabled` still refuses those calls, including under
`KRIOS_LLM=live`.

```bash
export KRIOS_LLM=live
krios run --question "Does a synthetic practice improve recall?" \
  --run-dir runs/live --call-log summary
krios approve-plan --run-dir runs/live --reason "Scope is right"
krios status --run-dir runs/live
krios calls --run-dir runs/live --agent critic
krios report --run-dir runs/live
krios report --run-dir runs/live --html
```

`--call-log` is `off`, `summary`, or `full`. Omit it to use
`[run_log].call_log` from the policy (`summary` in the shipped file) on a
new run, or the mode already saved on a resumed run. `summary` writes
`llm_calls.jsonl`. `full` also writes each redacted prompt and response
under `llm_calls/`. `krios calls --full` prints those files. Passing
`--call-log` on `approve-plan` or `decide` changes the mode for that command
and saves it.

By default every revised plan waits for a fresh approval. A follow-up that
only restates the approved scope does not replace it. To pre-approve a
bounded set of follow-up revisions at the initial approval, pass an envelope.
`N` cannot exceed `max_follow_up_rounds` (2), and the budget cannot exceed the
per-run cost ceiling. Code auto-approves a later revision only inside that
grant: no wider scope, no new source adapter, no non-public material, and
within the rounds and the budget. Anything else still stops for approval.
`krios status` lists the envelope and each line `approved under envelope <hash>`.
The report lists those auto-approvals, and a stop, when a report is rendered.
The shipped policy leaves this off. Set `[loops] follow_up_envelope = true`
to grant the policy rounds and budget on every approval. Pass
`--allow-follow-ups 0` to opt out of that for one run. The guardrails are in
[the design doc](design.md#follow-up-approval-envelope).

```bash
krios approve-plan --run-dir runs/live --reason "Scope is right" \
  --allow-follow-ups 2 --follow-up-budget 1.50
```

Stop a run that has not written a report. No finding is written, and a later
approve or decide is refused.

```bash
krios stop --run-dir runs/live --reason "Stop this follow-up"
```

If `krios status` shows an open card, the run is waiting. `krios decide`
records the choice and continues into synthesis when the gate can. A live
model still cannot raise a grade, cite an excluded record, or skip the
revision cap. Those checks are in code.

A budget or step-cap exhaustion escalates. The run keeps its state and does
not stop with a finding. Continue that card with `krios decide --choice resume`
or end it with `--choice end`. That choice is a budget grant. It is not the
crash-recovery command below.

`krios resume` reloads a run whose model call died before `state.json` was
saved (for example an Anthropic 400, credit balance too low). The controller
writes state before each model step and again if the call raises, so a new
run should not need this. Use it when the log or the store is ahead of
`state.json`. Resume marks cards already decided in the log, moves the id
counter past every id the log and the store already used, retries extractor
calls that failed in the provider, and continues routing. It stops at an open
blocking card, the same way `krios decide` does. It does not decide a card
for you.

```bash
krios resume --run-dir runs/live
```

`krios reextract` retries only the extractor calls that failed because the
provider or the transport failed. A malformed model reply stays rejected and
is not sent again. The retry still goes through the budget meter. If the
ceiling is already spent, the run stops on a `budget_or_cap` card and does
not call the model.

```bash
krios reextract --run-dir runs/live
```

A source with no abstract is not off-topic. Before exclusion, the run tries
OpenAlex (`abstract_inverted_index`) and then Crossref. Semantic Scholar is
not a configured source, so it is not called. If there is still no text, the
source is pending with reason `NO_TEXT` and is held for review. It is not
counted as `OFF_TOPIC`.

A work with no resolving DOI can still be verified. An arXiv id, an ACL
Anthology id, or an OpenAlex work id is enough. Otherwise code looks the
title and year up in OpenAlex and then Crossref and, when that fills the gap,
admits the source. `On the Dangers of Stochastic Parrots` and `Holistic
Evaluation of Language Models` are the cases this covers.

Deciding a card that is already resolved prints a notice and changes nothing:
no new decision row and no new `researcher_decision` event. A contradiction
the researcher already settled is not briefed again on the next follow-up.
A new contradicting source opens one card, and that card quotes the earlier
decision. The Critic's brief for that card includes both excerpts and the
source metadata.

The policy file sets a per-run cost ceiling of $5.00 (the proving-run value)
and a wall clock of 1,800 seconds of active work. Time spent waiting at a card
does not count. Before every model call the controller compares the run's
estimated spend (reported tokens times the per-model prices in `[models.*]`)
and its active time against those limits. When either is reached, no further
call starts: the run stops at a `budget_or_cap` card that names the limit and
the estimated spend, and the `budget_escalated` event records a halt code
(`COST_CEILING`, `WALL_CLOCK`, `STEP_CAP`, or `CALL_CEILING`). `krios status`
shows `estimated_spend_usd` and `active_seconds`. Resuming after a cost or
time halt grants one more ceiling of each. To give a run more room up front,
raise `per_run_cost_ceiling_usd` in the policy file before resuming. The
estimate errs high, so check the provider consoles for the billed amount.

Run logs (`events.jsonl`) and the per-call log (`llm_calls.jsonl` and
`llm_calls/`) are redacted as they are written: provider keys, bearer
tokens, and email addresses become `[REDACTED]`. The call log scrubs those
even when event redaction is off. Logs are kept for 90 days. To apply that
period:

```bash
krios prune-logs --root runs --dry-run   # list what would go
krios prune-logs --root runs
```

Only finished runs are pruned (reported, or ended with no open card). Each
pruned run keeps `state.json`, the evidence store, and `report.md`, plus an
`events.pruned.json` tombstone that counts removed events and call-log
lines. The per-call files go with `events.jsonl`. A pruned run can no longer
be replayed.

Claude Opus 5.5 and Sonnet 5.5 reject a `temperature` setting, so the
policy marks them `supports_temperature = false` and the request leaves it
out. Those roles run at the provider's default. The run's `models` event
lists them under `no_temperature_roles`. The Critic (Grok 4.7) still runs at
temperature 0.

Each `[models.*]` entry has an `effort` setting that controls how hard that
model thinks. It changes depth and cost, not randomness. The shipped values
are high for the Researcher and Synthesizer, medium for the
Extractor-Evaluator, and high for the Critic. Anthropic accepts low, medium,
high, xhigh, or max (sent as `output_config.effort`). xAI accepts low,
medium, high, or xhigh (sent as `reasoning.effort`). The policy loader rejects
any other value. Remove the key to use the provider default. The `models`
event records each role's effort.

Model calls use their own socket timeout, `request_timeout_seconds` on each
`[models.*]` entry (300 seconds as shipped; 300 is also the default when the
key is missing). Opus at high effort can think for a while before the first
byte comes back, and the old 30-second limit cut the first live call off.
OpenAlex and Zotero keep 30 seconds. A timed-out call is not retried. The CLI
prints one line naming the agent, the model, and the limit, for example
`researcher (claude-opus-5-5): POST api.anthropic.com timed out after 300 s`.
The 1,800-second wall clock is still checked before every call, so a run can
pass it by at most one call's timeout.

Every JSON-producing agent call uses structured outputs. The request carries
the task's JSON Schema: Anthropic as `output_config.format`
(`{"type": "json_schema", "schema": ...}`, beside `effort`), xAI as
`text.format` (`{"type": "json_schema", "name": ..., "schema": ..., "strict":
true}`). The provider then returns bare JSON. Before this, Opus 5.5 wrapped
valid JSON in a ```` ```json ```` fence and the strict parser rejected every
plan; the parser is unchanged and still rejects a fence or a preface. The
schemas come from the pydantic models in `krios/shuriken/agents/schemas.py`
and `schema.py` (see `krios/structured.py`). Anthropic does not accept string
length, numeric range, or `minItems` above 1, so those keywords are left out
of the wire schema; pydantic still checks them when the reply is parsed, and a
reply that breaks one is rejected as before. The `models` event records
`structured_output` per role. To turn it off for a role, set
`structured_output = false` in that `[models.*]` entry.

If a provider returns an error, the CLI prints the status and
the provider's own message (shortened and redacted) instead of a bare status
code.

What you can still do from a Python shell, without the CLI, is search, admit
normalized sources through `GovernanceEngine`, index admitted text, and run
`ExtractorEvaluator`. Live search clients are `openalex_from_env()` and
`zotero_from_env()` in `krios.shuriken.retrieval`. The model client is
`krios.providers.build_llm`. With the defaults, that client is the mock and
will not call a model. `KRIOS_LLM=live` selects the provider named in the
policy for that agent.
