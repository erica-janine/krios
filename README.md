<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/krios-banner-light.png">
    <img src="assets/brand/krios-banner-dark.png" alt="KRIOS: Knowledge &amp; Research Intelligence Orchestration System" width="800">
  </picture>
</p>

<p align="center"><em>Governed. Evidence-driven. Human-led.</em></p>

<p align="center">
  <a href="https://github.com/erica-janine/krios/actions/workflows/tests.yml"><img src="https://github.com/erica-janine/krios/actions/workflows/tests.yml/badge.svg" alt="tests status"></a>
</p>

# KRIOS

**KRIOS: Governed Research Intelligence.**

KRIOS is the Knowledge and Research Intelligence Orchestration System (*aka* the platform.)
It holds the evidence store, governance (tiering, sufficiency, grading, reason codes, and policy),
the run log, output-style rules, and the LLM wrapper. Later it will add an evaluation harness and
further research, synthesis, reporting, and submission tools. The Python package remains
`krios`.

> *Name:* KRIOS is named after Thane Krios from *Mass Effect*. Drell have
> perfect memory recall, which mirrors the platform's structured provenance
> memory.

## Problem and who it's for

AI research summaries are fluent whether or not the evidence behind them is
sound. A reader usually cannot tell which sentence rests on three independent
peer-reviewed studies and which rests on one abstract, whether a retracted paper
slipped in, or whether the model quietly smoothed over a contradiction.

KRIOS Shuriken is for analysts, researchers, and governance reviewers who need
**cited, auditable findings**: every claim traces to an excerpt and a locator,
weak evidence is graded and flagged instead of hidden, conflicts and thin
evidence go to a human, and the run leaves a log that can be replayed. It is a
research assistant that shows its work, not an answer engine.

See how it was tested in [`docs/evaluation.md`](docs/evaluation.md) (a golden
set of ten runs, scored against expectations written before each run) and read
real outputs in [`examples/`](examples/README.md).

## Shuriken

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/brand/shuriken-badge-light.png">
  <img src="assets/brand/shuriken-badge-dark.png" alt="Shuriken" width="110" align="left">
</picture>

**KRIOS Shuriken: An evidence-governed multi-agent research system** is the
first component on the platform. Shuriken is a four-agent system (Researcher,
Extractor-Evaluator, Critic, Synthesizer) under a code controller. It helps a
researcher investigate questions across public sources while keeping traceable
provenance from evidence to claims to conclusions.
<br clear="left">

> *Name:* Shuriken is named after Thane's weapon, the M-4 Shuriken. Its four-round
> burst matches the four agents here. Please be aware live model calls are billed.
> *See [Running KRIOS costs money](#running-krios-costs-money).*

## START HERE

> [!NOTE]
> Runbook. A step-by-step runbook for setting up and running Shuriken is in [`docs/shuriken/`](docs/shuriken/index.md). It starts with a free practice run that needs no API keys. To browse it as a website, run `pip install -e '.[docs]'` and then `mkdocs serve`. Once this change merges, it is published at <https://erica-janine.github.io/krios/runbook/> ([issue 29](https://github.com/erica-janine/krios/issues/29)).

## Design principles

- **Inspectable process, not just a fluent answer.** The researcher must know, not guess, what machine assistance produced.
- **The human stays responsible** for consequential interpretation. Shuriken escalates insufficient evidence, unresolved contradictions, ambiguity, and judgment calls rather than resolving them itself.
- **Observations are not evidence.** Tool results become evidence only after explicit extraction and evaluation, recorded with excerpt, locator, stance, and credibility.
- **LLM reasons; code governs.** The LLM interprets and reasons. Deterministic KRIOS code stores records, tracks status, keeps source metadata, enforces workflow rules, and decides when there is enough evidence to stop.
- **The governed record is the source of truth.** KRIOS's own record is
  the authority for what a run did. OpenAlex, Crossref, Zotero, and the
  AI models are inputs and never the authority, because their records can
  change and a Zotero library is the researcher's to edit. Within a run,
  `events.jsonl` is the append-only history and `evidence.sqlite` is the
  graded snapshot. `krios replay` re-runs the same decisions and checks
  that a projection of the snapshot and the log still matches. Each run
  has its own record, so there is no memory across runs yet
  ([#37](https://github.com/erica-janine/krios/issues/37), v1.4.0).
  External responses are not yet hashed or snapshotted
  ([#36](https://github.com/erica-janine/krios/issues/36), v1.3.0).
- **Structured memory, not chat history.** Short-term Shuriken working state plus a long-term SQLite store of sources, evidence, claim links, contradictions, searches, and decisions.

## Related systems

[Related systems](https://erica-janine.github.io/krios/related.html) compares KRIOS with
seven existing research tools, including Elicit, PaperQA2, DistillerSR, and
ResearchAgentLab. For each one it lists what overlaps and where KRIOS stands.

## Language convention

Project docs, architecture docs, code comments, and checkpoint outlines are in
**American English**. Shuriken's own output (plans, syntheses, escalation
messages) is in **UK English**, set in [`src/krios/output_style.py`](src/krios/output_style.py)
(`locale = "en-GB"`). Quoted evidence is always kept verbatim.

## The Shuriken loop

ReAct-style ([Yao et al., 2023](https://arxiv.org/abs/2210.03629)):

```mermaid
flowchart LR
    G[Goal] --> P[Plan] --> A[Act] --> O[Observe] --> E[Evaluate] --> U[Update]
    U --> D{Sufficient?}
    D -- "no, keep researching" --> C[Continue] --> P
    D -- "contradiction / ambiguity / judgment call" --> X[Escalate to researcher]
    D -- "sufficiency rule met" --> S[Stop: synthesize with provenance + uncertainty]
```

Actions: interpret question · build research plan · generate queries · retrieve
candidate sources · evaluate sources · extract evidence · triangulate across
independent sources · identify gaps/contradictions · targeted follow-up search ·
synthesize and escalate.

The sufficiency rule is KRIOS governance: every load-bearing key claim needs at
least three independent, credible T1 or T2 sources and no unresolved
contradiction. That default lives in [`config/policy.toml`](config/policy.toml)
and in `SufficiencyConfig` (3 sources, credibility cutoff 0.6). Sources are
tiered (T1/T2/T3), claims are graded (High/Medium/Low/Low-Med), and every
demotion, exclusion, or reversal is logged with one of eleven reason codes.
High means this deterministic source-count rule was met, not that a claim is
strongly supported: independence, method quality, and whether a source supports
the exact wording still involve judgment.

See [`docs/design.md`](docs/design.md) for details.

## Layout

```
config/policy.toml              versioned guardrail policy, including per-agent model ids
src/krios/cli.py                krios run, approve-plan, decide, resume, reextract, stop, status, report, calls, replay
src/krios/                      KRIOS platform
  evidence_store.py             SQLite provenance store, including append-only status changes
  sufficiency.py                deterministic stop rule (default: 3 independent T1/T2 sources)
  policy.py                     load and validate config/policy.toml
  governance/                   tiers, grades, reason codes, credibility, contradictions, replay
  guardrails/                   four lanes and the untrusted-content scan
  run_log.py                    JSONL activity log and the per-call model log
  output_style.py               UK English output convention and spelling check
  llm.py                        provider-agnostic LLM interface
  providers/                    Anthropic, xAI, and the mock client used by tests
  embeddings.py                 embedding interface; deterministic embedder by default
  chunking.py                   structure-aware chunks for the vector index (built and tested, not yet wired into question runs)
  vector_store.py               sqlite-vec index; Chroma is a deferred fallback (built and tested, not yet wired into question runs)
  shuriken/                     Shuriken agent system
    loop.py                     earlier ReAct outline; question runs use controller.py
    controller.py               plan, approve, retrieve, gate, synthesis, draft review
    envelope.py                 optional follow-up approval envelope and its guardrails
    report.py                   Markdown report and the output-checkpoint checks
    plan_search.py              depth-2 plan search (pure code; proposer and critic are injected)
    bounds.py                   follow-up cap, draft-review cap, run-budget outcome
    budget.py                   per-run cost and wall-clock meter
    state.py                    agent working state
    escalation.py               packaging issues for the human researcher
    retrieval/                  OpenAlex and Zotero adapters, normalization, dedupe
    agents/                     Researcher, Extractor-Evaluator, Critic, Synthesizer
    tools/
      search.py                 search interface (abstract)
      retrieve.py               retrieval interface (abstract)
tests/                          store, sufficiency, output style, policy, guardrails, G01–G24, P2–P4
examples/
  synthetic-recall/             mock fixtures, scripts, and a question that reaches a report
  reports/                      nine sample reports from live-model runs, indexed in examples/README.md
docs/
  design.md                     design summary, including what P1 through P4 implement
  runbook.md                    environment, secrets, tests, and mock and live question runs
  testing.md                    test catalog, CI records, and release snapshots
  jackline.md                   the Jackline: KRIOS platform governance discipline
  evaluation.md                 evaluation criteria, golden-set scorecard, and findings
  evaluation/                   charts for the scorecard
  security/
    maestro-threat-mapping.md   MAESTRO threat mapping and hardening roadmap (v1.2.0)
```

## Setup

<a id="running-krios-costs-money"></a>

> [!WARNING]
> **Running KRIOS costs money**
>
> Live runs call paid APIs from two providers: Anthropic (Claude Opus,
> `claude-opus-5-5`, for the Researcher and the Synthesizer; Claude Sonnet,
> `claude-sonnet-5-5`, for the Extractor-Evaluator) and xAI (Grok 4.7,
> `grok-4.7`, for the Critic). You need a funded API account with **both**,
> with `ANTHROPIC_API_KEY` and `XAI_API_KEY` set.
>
> API billing is separate from consumer subscriptions. A Claude Pro or Max
> plan, or a Grok or X subscription, does not cover API usage. Fund the
> accounts in the [Anthropic Console](https://console.anthropic.com/settings/billing)
> and the [xAI Console](https://console.x.ai). Use auto-reload, or keep enough
> balance for the run. A run stops if a provider rejects calls for low credit.
>
> Observed cost: live-004 cost about US$1.81 (about 19 minutes). live-005
> passed US$2.98 before it was stopped. Costs vary with question breadth,
> sources retrieved, and follow-up rounds.
>
> Every run has a hard budget ceiling, enforced by code:
> `per_run_cost_ceiling_usd` in `[budget]` of
> [`config/policy.toml`](config/policy.toml), shipped default `5.0` (US$5.00).
> An optional follow-up budget is the `--follow-up-budget` flag on
> `krios approve-plan` and `krios decide`. The shipped policy sets
> `follow_up_envelope_budget_usd = 0.0`. Code enforces that cap as well.
>
> Offline mock mode runs for free and needs no API keys. `KRIOS_LLM`
> selects the mode. When it is unset, the default is `mock`, and any value
> other than `live` stays on the mock. Only `KRIOS_LLM=live` builds a paid
> client. The tests set `KRIOS_LLM=mock` and do not call the providers.

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
```

Live model calls are billed. Review [the warning above](#running-krios-costs-money)
before you set `KRIOS_LLM=live`.

`pytest` does not call a model or the network. Keys are not stored in the
repo. See [`docs/runbook.md`](docs/runbook.md) for the environment variables
used by a live run (`ANTHROPIC_API_KEY`, `XAI_API_KEY`, `ZOTERO_API_KEY`,
`ZOTERO_LIBRARY_ID`, and `OPENALEX_MAILTO`). The OpenAlex polite-pool address
can also be set as `retrieval.openalex_mailto` or `--openalex-mailto`. The
environment variable overrides the policy value, and the flag overrides both.
The shipped policy leaves the address empty. See
[`config/openalex.example.toml`](config/openalex.example.toml) for the
placeholder `you@example.com`. Do not commit a real address.

[`docs/testing.md`](docs/testing.md) lists every test, what CI saves, and how a
published release keeps those reports.

## Status

**P4 synthesis and report** is implemented on the P1 governance core, the P2
retrieval grounding, and the P3 controller. The evidence store, the
three-source sufficiency rule, tier ceilings, claim grades, the eleven reason
codes, append-only status changes, the four guardrail lanes, and deterministic
replay are implemented and tested. Plan search is capped at depth 2, beam 2,
9 plans, 25 calls, and 3 minutes. A substantive contradiction gets one brief
that does not rule. On a claim the researcher has already decided, a new
contradiction that is not materially new is attached as a qualifier under
that decision, and materially new ones share one card
(`[loops] settled_contradictions`). A recorded decision settles the pair and,
by default, keeps the claim contested with the decision shown, so it cannot
be High (`[loops] decided_contradictions`). Draft review is capped at two revisions, then a decision
card.

P2 adds OpenAlex and Zotero adapters, DOI and identity duplicate
exclusion in governance, chunking and a sqlite-vec index that are
built and tested but not yet used in question runs, per-agent model
configuration, and the Extractor-Evaluator. Claude
Opus (`claude-opus-5-5`) and Claude Sonnet (`claude-sonnet-5-5`) are the
current Claude API ids for Opus 5.5 and Sonnet 5.5, checked on November 16,
2026 against Anthropic's models overview. The Critic stays on Grok 4.7, a
different family. P3 adds the Researcher, the read-only Critic, and the
controller. P4 adds the Synthesizer, Critic draft review, and a Markdown
report. A question can run from approval to `report.md` with fixtures and a
mock model. See [`examples/synthetic-recall`](examples/synthetic-recall/README.md).
A docx renderer is not in this phase.

Each agent's model, price, and reasoning `effort` are set per role in
`[models.*]` in `config/policy.toml`. The shipped effort is high for the
Researcher and Synthesizer, medium for the Extractor-Evaluator, and high for
the Critic. The Claude 5.5 models reject `temperature`, so those roles run
without it (`supports_temperature = false`).

Every agent call whose reply the code parses as JSON sends that task's JSON
Schema to the provider (structured outputs), so the model can only return
bare JSON. The schemas are built from the pydantic models the parser checks,
and the parser still rejects a code fence or a preface. Each role has
`structured_output = true` in `[models.*]`; set it to false to send no schema.

Each run has a per-run budget: a $5.00 estimated-cost ceiling (the
proving-run value, to be raised later) and 1,800 seconds of active work. The
controller checks both before every model call. A run that reaches either
stops at a budget card with its state saved, and `krios decide` can resume or
end it. Run logs are redacted as they are written and kept for 90 days;
`krios prune-logs --root <runs folder>` removes older logs from finished
runs, including the per-call model log.

If a model call dies before the run's saved state catches up (for example
a provider error such as a low credit balance), `krios resume --run-dir <run>`
reloads the run, reconciles `state.json` with the event log and the store,
and continues to the next blocking card. `krios reextract --run-dir <run>`
retries only the extractor calls that failed in the provider or the transport.
Both still go through the budget meter and neither decides a card for you. See
the [runbook](docs/runbook.md).

`krios run`, `krios approve-plan`, and `krios decide` take `--call-log
off|summary|full`. The default is `[run_log].call_log` in
`config/policy.toml`, which is `summary`: one `llm_calls.jsonl` line per
model call (agent, model, timestamp, tokens in and out, cost, duration, and
outcome). `full` also writes the prompt and response under `llm_calls/`.
The call log always scrubs API keys, bearer tokens, and email addresses,
including when event redaction is off. `off` writes no per-call log.
`krios calls
--run-dir <run> [--agent ROLE] [--full]` prints that log. Omitting the flag
on a later command keeps the mode saved with the run.

When the Critic reviews a draft, the run always records a
`critic_draft_verdict` event (verdict, reasons, and issues), whether or not
the per-call log is on. A `draft_review_failed` card carries those reviews,
and `krios status` prints them. The same list is stored as `critic_reviews`
in `state.json` so a report can quote them. The currency window is still
provisional and unset in `config/policy.toml`. So are the credibility weights
and the scholarly-book ceiling. High counts independent sources, not source
types; that choice is still open.

## Roadmap and known limitations

Planned work is listed by target version on the
[roadmap](https://github.com/erica-janine/krios/milestones), and
[ongoing issues](https://github.com/erica-janine/krios/issues) are tracked
on the issues page.

- **MAESTRO mapping.** The [MAESTRO threat mapping](docs/security/maestro-threat-mapping.md)
  maps KRIOS Shuriken controls to the MAESTRO agentic-AI threat-modeling
  framework, threat by threat, against v1.2.0. Its remaining Partial and Gap
  items form the hardening roadmap. The MAESTRO layer tags in
  [`docs/testing.md`](docs/testing.md) are a reading aid, not the mapping.
- **Golden set.** A first golden set of ten runs (E1 through E7 and a
  calibration case, with two reruns) is scored in
  [`docs/evaluation.md`](docs/evaluation.md), with
  [sample reports](examples/README.md). Its fixtures and run harness are not
  in this repository, and the planned P5 cases E8 through E10 are not run yet.
- **Seeded attacks.** The seeded-attack cases SA-01 through SA-15 are not in
  this repository. See [Known gaps](docs/testing.md#known-gaps--planned-tests).

## Releases

The current release is **v1.2.0**. KRIOS follows
[Semantic Versioning](https://semver.org). Each release is tagged `vX.Y.Z` and
published on the [Releases page](https://github.com/erica-janine/krios/releases)
with the test and coverage reports from CI attached. See
[`CHANGELOG.md`](CHANGELOG.md) for what changed in each version.

## Documentation

The `docs/` folder holds the [design summary](docs/design.md), the
[runbook](docs/runbook.md), the [test catalog](docs/testing.md), the
[Jackline](docs/jackline.md) governance discipline, the
[MAESTRO threat mapping](docs/security/maestro-threat-mapping.md), and the
[evaluation](docs/evaluation.md) with its golden-set scorecard. Sample reports
are in [`examples/`](examples/README.md).
The documentation site, built from `docs/` with MkDocs, covers how to run
Shuriken and each component. Once this change merges, it is published at
<https://erica-janine.github.io/krios/runbook/>.

## License and Additional Information

KRIOS is licensed under the [Apache License, Version 2.0](LICENSE).
See [`NOTICE`](NOTICE) for the copyright attribution.

*This repository is Erica Henson's Carnegie Mellon (Emeritus) Agentic AI
capstone, and it lays groundwork for her PhD research.*
