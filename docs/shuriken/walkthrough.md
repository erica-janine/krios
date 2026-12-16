# Your first live run, step by step

**What you'll learn:** how to run one real question from start to finish, how
follow-up rounds and budgets work, and roughly what a run costs and how long it
takes.

> [!IMPORTANT]
> **This page spends real money.** Every command below that calls a model is
> billed to your Anthropic and xAI API accounts. The per-run ceiling is
> US$5.00 (`per_run_cost_ceiling_usd = 5.0`), enforced by code before every
> model call. If you haven't done the free [mock run](index.md#3-your-first-run-for-free)
> yet, start there.

## Before you begin

1. Do the [mock run](index.md#3-your-first-run-for-free) once, so the commands
   and cards are familiar.
2. Fund both API accounts. A run stops if a provider rejects calls for low
   credit. Auto-reload, or a comfortable balance, avoids that.
3. Export your keys and the OpenAlex email (see
   [Before you start](index.md#2-before-you-start)).
4. Read [Asking a good question](asking-questions.md) and write your question
   down.

## What to expect: time and cost

- **Cost.** In the published evaluation, single live runs cost between $0.33
  and $4.80, and no run went over the $5.00 ceiling. For a sense of scale, one earlier live run
  on a broad question, live-004, cost about $1.81 and took about 19 minutes. Cost grows with how
  broad the question is, how many sources come back, and how many follow-up
  rounds run.
- **Time.** Each run has 1,800 seconds (30 minutes) of **active** work
  (`wall_clock_seconds = 1800`). Time spent waiting for you at a card doesn't
  count, so you can take a break at any card. One model call may run up to its
  300-second timeout after the check that let it start, so a run can pass the
  limit by at most one call.
- **The estimate errs high.** `estimated_spend_usd` in `krios status` uses
  reported tokens times the list prices in `[models.*]`, with no cache or batch
  discounts. Check the provider consoles for the billed amount.

## Step 1: Switch to live mode

```bash
export KRIOS_LLM=live
```

Only the exact value `live` builds a paid client. Any other value, or unset,
stays on the free mock. For a live run, leave out `--fixtures` and `--scripts`.

## Step 2: Ask your question

```bash
krios run --question "Does a synthetic practice improve recall?" \
  --run-dir runs/live --call-log full
```

Use your own question and a new `--run-dir` for each run. The Researcher
proposes plans, the Critic scores them, and the run stops at a `plan_approval`
card. Nothing has been searched yet.

**We recommend `--call-log full` for live runs.** The shipped default is
`summary`: one `llm_calls.jsonl` line per model call, with the agent, model,
tokens, cost, and duration. `full` adds each redacted prompt and response under
`llm_calls/`. When something looks off, such as a draft the Critic rejected or a
claim that was refused, you can read exactly what a model was asked and what it
said (`krios calls --full`, or `krios calls --mismatches`). Logging costs disk
space only, not API spend, and secrets are redacted either way.

Two things to know:

- Set it on `krios run`. The run remembers the setting for `approve-plan`,
  `decide`, and `resume`; pass `--call-log` again on a later command only to
  change it.
- Full prompts contain your question and the retrieved source text. Look through
  `llm_calls/` before you share a run folder.

## Step 3: Check the plan

```bash
krios status --run-dir runs/live
```

Look at `plan_scope`, the claims under `grades:`, and any
`uncovered_question_parts` or `direct_answer_missing` warning on the card. If
the plan isn't right, edit it now. Editing the plan is cheap compared with
researching the wrong thing. See [Asking a good question](asking-questions.md).

## Step 4: Approve, and decide on follow-up rounds

```bash
krios approve-plan --run-dir runs/live --reason "Scope is right"
```

This is where most of the spending happens. The command runs in your terminal
until the run either writes a report or reaches a card that needs you. Along
the way Shuriken:

1. searches OpenAlex (and Zotero, if configured),
2. reads each source and extracts excerpts with a stance and a proposed tier,
3. has code check tiers, credibility, duplicates, and retractions, and grade
   each claim,
4. runs targeted follow-up searches for claims that are short of evidence (at
   most `max_follow_up_rounds = 2`),
5. drafts the report, and
6. has the Critic review the draft (at most `max_draft_revisions = 2`
   revisions).

### Follow-up rounds and budgets

By default, every revised plan waits for a fresh approval from you. That's the
safest setting, but it means a follow-up round stops for you each time it needs
to change the plan. To pre-approve a bounded set of follow-up revisions, pass an
**envelope** when you approve:

```bash
krios approve-plan --run-dir runs/live --reason "Scope is right" \
  --allow-follow-ups 2 --follow-up-budget 1.50
```

- `--allow-follow-ups N` pre-approves up to N follow-up plan revisions. N can't
  exceed `max_follow_up_rounds` (2). `0` opts out.
- `--follow-up-budget X` caps spending on follow-up work at X US dollars. It
  can't exceed the per-run ceiling.

Code auto-approves a revision only inside that grant: the same question, no
wider scope, no new source adapter, no non-public material, and within the
rounds and the budget. Anything else still stops for you. When a round reaches
its spend cap, it keeps the results it already paid for and stops at an
`insufficient_evidence` card that says the cap was reached.

The shipped policy leaves the envelope off (`follow_up_envelope = false`), so
nothing is pre-approved unless you pass these flags.

## Step 5: Keep an eye on it

From a second terminal, you can check progress at any time:

```bash
krios status --run-dir runs/live
krios calls --run-dir runs/live
```

`krios status` shows the phase, open cards, grades, `estimated_spend_usd`, and
`active_seconds`. `krios calls` lists each model call with its tokens, cost,
duration, and outcome; add `--agent critic` (or `researcher`,
`extractor_evaluator`, `synthesizer`) to see one role. Neither command advances
the run.

## Step 6: Answer any cards

If the run stops at a card, `krios status` shows it under `cards:` with its id,
type, and a plain-language description. Answer it with `krios decide`:

```bash
krios decide --run-dir runs/live --card CARD --choice CHOICE --reason "..."
```

`krios decide` records your choice and continues the run until the report or
the next card. [When Shuriken stops and asks you](cards.md) explains every card
and its choices.

## Step 7: Read the report

```bash
krios report --run-dir runs/live
krios report --run-dir runs/live --html
```

`report.md` (and `report.html`, if you asked for it) are in the run folder.
Neither command calls a model, so they cost nothing. Next, learn how to
[read your report](reading-reports.md).

## If you need to stop

```bash
krios stop --run-dir runs/live --reason "Stop this follow-up"
```

`krios stop` stops the run before its next step. No finding is written, and a
later approval or decision is refused (`The run is stopped`).

## Your live-run checklist

- [ ] Mock run done
- [ ] Both API accounts funded
- [ ] Keys and `OPENALEX_MAILTO` exported; `KRIOS_LLM=live`
- [ ] New `--run-dir` for this question
- [ ] Plan checked; no unexpected `uncovered_question_parts` or
      `direct_answer_missing`
- [ ] Follow-up envelope decided (or left off)
- [ ] Every card answered with a real reason
- [ ] Report read; billed amount checked in the provider consoles
