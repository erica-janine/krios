# Shuriken runbook: from your first question to a report you can defend

This runbook is for someone using KRIOS Shuriken for the first time. It starts
with what Shuriken does, gets you set up, and walks you through a free practice
run. When you're ready for a real question, the
[live-run walkthrough](walkthrough.md) takes you through one from start to
finish.

> [!IMPORTANT]
> **Live runs cost real money. Mock runs are free.**
>
> A live run (`KRIOS_LLM=live`) calls paid Anthropic and xAI APIs. Every run
> has a hard ceiling enforced by code: `per_run_cost_ceiling_usd = 5.0`
> (US$5.00) in `[budget]` of `config/policy.toml`. In the published
> evaluation, single live runs cost between $0.33 and $4.80. A Claude Pro or
> Max plan, or a Grok or X subscription, does not cover API usage; you need
> funded API accounts with both providers.
>
> Mock mode is the default. It needs no keys, makes no network calls, and costs
> nothing. Only `KRIOS_LLM=live` builds a paid client. Everything on this page
> runs in mock mode.

**On this page**

1. [What Shuriken does for you](#1-what-shuriken-does-for-you)
2. [Before you start](#2-before-you-start)
3. [Your first run, for free](#3-your-first-run-for-free)

**The rest of the runbook**

- [Tools and approaches: sources, models, rules, and storage](tools-and-approaches.md)
- [Asking a good question](asking-questions.md)
- [Your first live run, step by step](walkthrough.md)
- [When Shuriken stops and asks you](cards.md)
- [Reading your report](reading-reports.md)
- [Curating your results](curating.md)
- [When things go wrong](troubleshooting.md)
- [Reference: commands, policy, reason codes, glossary](reference.md)
- [What's coming](roadmap.md)
- [Developer runbook](../runbook.md): environment, secrets, tests, and the
  maintainer's view of mock and live runs

---

## 1. What Shuriken does for you

**What you'll learn:** what Shuriken does, what it leaves to you, and the shape
of a run.

Shuriken is a research assistant that shows its work. You give it a question.
It plans how to research it, searches public scholarly sources, reads what it
finds, weighs each source, and writes a report in which every claim points back
to an exact excerpt. It is not an answer engine. When the evidence is thin,
contested, or needs a judgment call, Shuriken stops and asks you.

Four AI agents do the reading and writing:

- The **Researcher** turns your question into a plan: the scope, the key
  claims to test, and the search queries.
- The **Extractor-Evaluator** reads each source and pulls out excerpts, each
  with a stance (supports, contradicts, or neutral) and a proposed tier.
- The **Critic** checks the plan, challenges tiers, and reviews the draft. It
  runs on a different model family from the other three, so it is not grading
  its own work.
- The **Synthesizer** writes the draft report from the committed evidence.

**The AI reasons; the code governs.** The agents interpret and write, but
deterministic code keeps the records, sets tier ceilings, counts sources,
assigns grades, enforces budgets, and decides when there is enough evidence to
stop. An agent cannot raise a grade, cite an excluded source, or skip the
review cap. So what you get is a report with an evidence trail, plus a log you
can replay, not just a fluent answer.

**What Shuriken won't do:**

- It won't settle a genuine contradiction for you. It writes a short brief that
  doesn't rule and hands you a decision card.
- It won't start searching until you approve the plan.
- It won't write to your Zotero library. KRIOS only reads from Zotero today.
  Writing results back to Zotero is planned
  ([issue #28](https://github.com/erica-janine/krios/issues/28)).

**The loop at a glance:**

```mermaid
flowchart LR
    Q[Your question] --> P[Plan] --> A{You approve?}
    A -- yes --> S[Search] --> R[Read and extract] --> G[Code checks the evidence]
    G -- enough evidence --> D[Draft] --> C[Critic review] --> Rep[Report]
    G -- thin, contested, or a judgment call --> K[Card: Shuriken asks you]
    C -- declined twice --> K
    K --> G
```

Want to know which services and models Shuriken uses, and why it trusts some
sources more than others? See [Tools and approaches](tools-and-approaches.md).

Every time Shuriken stops, it opens a **decision card**. You answer it with a
choice and a reason, and the run continues. Stopping is the system doing its
job, not a failure. See [When Shuriken stops and asks you](cards.md).

## 2. Before you start

**What you'll learn:** what you need, how to install Shuriken, and how to check
that it works.

### What you need

- **Python 3.11 or newer.**
- **A copy of the repository.**
- For live runs only:
  - A funded **Anthropic API** account (`ANTHROPIC_API_KEY`) for the
    Researcher, Extractor-Evaluator, and Synthesizer.
  - A funded **xAI API** account (`XAI_API_KEY`) for the Critic.
  - An **email address for OpenAlex's polite pool** (`OPENALEX_MAILTO`).
    OpenAlex does not load without one.
  - Optional: a **Zotero library** to search (`ZOTERO_API_KEY`,
    `ZOTERO_LIBRARY_ID`, and `ZOTERO_LIBRARY_TYPE`, which is `user` by default
    or `group`).

You don't need any keys for the mock run on this page or for the tests.

### Install

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

You don't need anything else to get started. The optional local embedding model
(`pip install -e '.[embeddings]'`) isn't used by question runs yet, because the
vector index and chunking code are built and tested but not wired into them.

### Check that it works

```bash
krios --version
pytest
```

`krios --version` prints the installed version (for example, `krios 1.2.0`).
`pytest` never calls a model or the network: it forces mock mode and disables
live HTTP for every test. At v1.2.0 it runs 259 tests, and all should pass.

### Setting keys for later (live runs only)

When you're ready for a live run, export the keys in your shell. Never commit
them, and don't put them in a file in the repository. KRIOS does not load a
`.env` file on its own, and it never writes a key into its logs.

```bash
export ANTHROPIC_API_KEY="..."
export XAI_API_KEY="..."
export OPENALEX_MAILTO="your-email-address"
# Optional Zotero search:
export ZOTERO_API_KEY="..."
export ZOTERO_LIBRARY_ID="..."
```

Don't set `KRIOS_LLM=live` yet. Leaving `KRIOS_LLM` unset keeps you on the free
mock.

## 3. Your first run, for free

**What you'll learn:** how to run a question in mock mode, what lands in the run
folder, and how to answer your first card.

The repository ships a practice scenario,
[`examples/synthetic-recall`](../../examples/synthetic-recall/README.md). Its
sources and model replies are synthetic, so nothing here is a real citation.
Make sure `KRIOS_LLM` is unset (or set to `mock`), then run these from the
repository root.

### Step 1: Ask the question

```bash
krios run \
  --question "Does a synthetic practice improve recall?" \
  --run-dir runs/synthetic-recall \
  --fixtures examples/synthetic-recall/fixtures.json \
  --scripts examples/synthetic-recall/scripts.json
```

Shuriken plans, freezes the plan, and stops. Nothing has been searched yet.

```text
phase: await_approval
plan_version: 1
plan_approved: false
plan_hash: 98152f38016bde2de96767fdae6a852be6eca6ad3091c663c3f4946e2670451e
carries_finding: false
envelope: off
open_cards:
- id-0001 plan_approval The frozen plan is waiting for approval. No search runs until you approve it.
```

### Step 2: Look before you approve

```bash
krios status --run-dir runs/synthetic-recall
```

```text
phase: await_approval
question: Does a synthetic practice improve recall?
plan_version: 1
plan_approved: false
plan_hash: 98152f38016bde2de96767fdae6a852be6eca6ad3091c663c3f4946e2670451e
plan_scope: public scholarly sources
steps: 1
carries_finding: false
envelope: off
estimated_spend_usd: 0.0000
active_seconds: 0.0
cards:
- id-0001 plan_approval open [wait] The frozen plan is waiting for approval. No search runs until you approve it.
grades:
- claim-plan-1-0 None contested=false carries_finding=false
```

`krios status` is safe to run any time. Reading it doesn't advance the run or
its clock. Here you can see the plan's scope, the one claim it will test
(`claim-plan-1-0`, not graded yet), and the open plan-approval card.

### Step 3: Approve the plan

Every decision needs a reason. The reason goes into the run's decision log and
the report.

```bash
krios approve-plan --run-dir runs/synthetic-recall --reason "Scope is right"
```

Shuriken now searches, reads, grades, drafts, has the Critic review the draft,
and writes the report:

```text
phase: reported
plan_version: 1
plan_approved: true
plan_hash: 98152f38016bde2de96767fdae6a852be6eca6ad3091c663c3f4946e2670451e
carries_finding: true
envelope: off
handoff: The report is written from committed evidence. Grades match the code.
report: report.md
open_cards:
- id-0005 retraction_after_use A retracted source was excluded before tiering.
```

### Step 4: Read the report

```bash
krios report --run-dir runs/synthetic-recall
krios report --run-dir runs/synthetic-recall --html
```

The first prints the Markdown report. The second writes `report.html`, a single
self-contained page you can open in a browser, and prints that HTML instead.
Neither calls a model.
Here's the heart of the report:

```text
## Findings

### A synthetic practice improves recall.

Claim id: `claim-plan-1-0`

- Grade: High
- Contested: no
- Flagged: no

The synthetic studies support a higher recall after the practice.

Citations:

- id-0006 (T1, p. 2) — Synthetic, 2024, "Synthetic study s1", doi:synthetic:10.0000/s1, [link](https://synthetic.example/s1): "The synthetic result held."
- id-0007 (T1, p. 2) — Synthetic, 2024, "Synthetic study s2", doi:synthetic:10.0000/s2, [link](https://synthetic.example/s2): "The synthetic result held."
- id-0008 (T1, p. 2) — Synthetic, 2024, "Synthetic study s3", doi:synthetic:10.0000/s3, [link](https://synthetic.example/s3): "The synthetic result held."
```

Three independent T1 sources support the claim, so it is graded High. High
means the claim **met the source-count rule**; it doesn't mean the claim is
strongly supported. [Reading your report](reading-reports.md) explains what
that means and how to follow a claim back to its sources.

Shuriken's own output is in UK English (for example, "de-prioritised"), and
quoted evidence is kept verbatim.

### Step 5: Clear your first card

The run is reported, but one card is still open: a retracted source was found
and excluded before tiering. It's a review notice, so it didn't block the
report. Clear it with your first `krios decide`:

```bash
krios decide --run-dir runs/synthetic-recall --card id-0005 --choice regrade \
  --reason "The synthetic retraction is already excluded"
```

If you pick a choice the card doesn't offer, Shuriken tells you which choices
are valid and changes nothing:

```text
choice must be one of: regrade
```

Leaving the reason empty is refused too:

```text
a researcher decision requires a reason
```

Deciding a card that's already resolved prints a notice and changes nothing:

```text
notice: Card id-0005 is already resolved. Nothing was changed.
```

### Step 6: Prove it's reproducible

```bash
krios replay --run-dir runs/synthetic-recall
```

```text
replay: match
```

Replay runs the same question and the same decisions into a new folder and
checks that the governance results match.

### What's in the run folder

| File | What it holds |
|---|---|
| `state.json` | The run's phase, plan, cards (including each card's `options`), and decision log |
| `events.jsonl` | The run log: every step, status change, and decision, redacted as it's written |
| `llm_calls.jsonl` | The per-call model log: one line per call with the agent, model, tokens, cost, duration, and outcome |
| `evidence.sqlite` | The evidence store: sources, excerpts, claims, contradictions, and decisions |
| `report.md` | The report, written once a draft is released |
| `report.html` | Written when you run `krios report --html` |

A full call log (`--call-log full`) also writes an `llm_calls/` folder with each
redacted prompt and response. For what each file holds, what's redacted, and
what's safe to share or delete, see
[Where everything is stored](tools-and-approaches.md#part-3-where-everything-is-stored).

**Next:** read [Tools and approaches](tools-and-approaches.md) to see how
Shuriken works under the hood, then learn how to
[ask a good question](asking-questions.md) and try
[your first live run](walkthrough.md).
