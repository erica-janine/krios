# When Shuriken stops and asks you

**What you'll learn:** what decision cards are, what each card means, which
choices it offers, and what to pick when you're unsure.

## Why Shuriken stops

A card is Shuriken handing a judgment call to you. It opens one when the
evidence is thin, sources disagree, a draft fails review, a budget is reached,
or something needs a human eye. Stopping is the system doing its job: the
alternative would be an AI quietly deciding for you.

Each card has an id (such as `id-0005`), a type, a mode, and a plain-language
description. `krios status --run-dir RUN` lists them:

```text
cards:
- id-0001 plan_approval resolved [wait] The frozen plan is waiting for approval. No search runs until you approve it.
- id-0005 retraction_after_use open [review_queue] A retracted source was excluded before tiering.
```

- **`[wait]` and `[stop]`** cards pause the run until you decide.
- **`[review_queue]`** cards are for your review. Most of them also hold the
  run; a few (suspect content, non-public material, and retraction) are
  notices that don't block the report.

## How to answer a card

```bash
krios decide --run-dir RUN --card CARD --choice CHOICE --reason "Why you chose it"
```

- **Every decision needs a reason.** An empty reason is refused (`a researcher
  decision requires a reason`). Your reason goes into the decision log, the run
  log, and the report's Decisions section, so write it for a future reader.
- **Finding a card's choices.** `krios status` doesn't print a card's choices.
  The tables below list them, and each card in `state.json` has an `options`
  list. If you pass a choice the card doesn't offer, Shuriken prints the valid
  ones and changes nothing, for example `choice must be one of: regrade`.
- **Deciding twice is harmless.** Deciding a card that's already resolved
  prints a notice and changes nothing.

## The cards

### Plan approval (`plan_approval`)

**What it means.** The Researcher's plan is frozen and waiting for you. No
search runs until you approve it.

| Choice | What happens |
|---|---|
| `approve` | Searching starts. You can add a follow-up envelope (`--allow-follow-ups`, `--follow-up-budget`). |
| `edit` | Needs `--scope "..."`. Replans under the new scope by default, or only rewords the scope with `--edit-mode text`. You get a new approval card. |
| `reject` | Ends the run with no finding. |

**When you're unsure:** if the card warns `uncovered_question_parts` or
`direct_answer_missing`, edit the scope. Otherwise, approve. See
[Asking a good question](asking-questions.md).

### Contradiction (`genuine_contradiction`)

**What it means.** Two credible sources disagree on a claim. The Critic writes
a brief with both excerpts and the source details. The brief doesn't rule;
you do. A claim with a live contradiction can't be High.

| Choice | What happens |
|---|---|
| `record_decision` | Records your judgment and settles the pair so it isn't reopened. By default, the claim stays contested with your decision shown next to it (`Contested: yes, decision recorded`), so it still can't be High. |

**When you're unsure:** read both excerpts and say in your reason what you
think explains the disagreement (for example, different outcome measures or
populations). If a later source disagrees in the same way, Shuriken attaches it
as a qualifier under your decision instead of opening a new card. Only a
materially new contradiction opens another card, and that card quotes your
earlier decision.

The policy setting `[loops] decided_contradictions = "clear"` makes a decision
clear the contest instead. The shipped value is `"keep_contested"`.

### Insufficient evidence (`insufficient_evidence`)

**What it means.** After the follow-up cap, a claim is still short of three
independent T1 or T2 supporting sources. The card says what the gate counted:
the independent supporting groups against the three needed, plus how many
contradicting and neutral sources it lists for context only. Supporting
excerpts are listed first. A card can list seven T2 sources and still be short
if only two of them support the claim.

| Choice | What happens |
|---|---|
| `accept_flagged` | Continues to synthesis with the claim at its current grade. It is reported with a flag and doesn't pass release criteria. |
| `widen` | Needs `--scope "..."` with a different scope. Revises the plan and searches again. |
| `drop` | Ends the run with no finding. |

**When you're unsure:** `accept_flagged` is the honest default when the
literature is thin. A flagged Low or Medium claim, clearly labeled, is a real
result. Widen only when you think the scope was too narrow, because widening
costs more.

### Budget or step cap (`budget_or_cap`)

**What it means.** The run reached a limit: the cost ceiling
(`COST_CEILING`), active time (`WALL_CLOCK`), the step cap (`STEP_CAP`), or a
call ceiling (`CALL_CEILING`). No further model call starts. The run keeps its
state and doesn't write a finding.

| Choice | What happens |
|---|---|
| `resume` | Grants more room and continues. After a cost or time halt, you get one more ceiling of each ($5.00 and 1,800 seconds as shipped). After a step-cap halt, you get another step allowance (`--max-steps`, 20 by default). |
| `end` | Ends the run with no finding. |

This card also opens, with `end` as the only choice, when no candidate plan
reached the acceptance threshold.

**When you're unsure:** check `estimated_spend_usd` in `krios status` and the
provider consoles. Resume if the run is close to a report and the spend is
acceptable to you; end it if not. Choosing `resume` here is a budget grant. It
is not the crash-recovery command `krios resume` (see
[troubleshooting](troubleshooting.md)).

### A draft that failed review (`draft_review_failed`)

**What it means.** The Critic declined the draft after two revisions. The card
lists each review: the verdict, the note, and any issues. `krios status` prints
them, and they're saved in `state.json` under `critic_reviews`.

| Choice | What happens |
|---|---|
| `human_edit` | You fix the draft yourself and release it. Needs `--draft-file` or `--draft-text`. |
| `accept_flagged` | Releases the last draft that passed the code checks, with the Critic review marked as waived. |
| `rerun` | Starts another capped review cycle (this costs more). |
| `end` | Ends the run with no finding. (Cards opened before `human_edit` existed offer `edit` instead, which means the same as `end`.) |

**Using `human_edit`:**

1. Print the held draft:

   ```bash
   krios draft --run-dir RUN --out draft.json
   ```

2. Edit the sentence text in `draft.json`. Keep each sentence's claim id,
   grade, flags, and citations unless you mean to change them.
3. Pass it back:

   ```bash
   krios decide --run-dir RUN --card CARD --choice human_edit \
     --reason "Corrected the misread figure" --draft-file draft.json
   ```

Your edited draft goes through the same code checks as a model draft:
committed and admitted citations only, grades that match the store, every plan
claim present, source accounting, UK spelling in the prose, and no personal
data. If a check fails, the command prints the reasons and the card stays open.
A passing draft is released as human-edited and flagged: the report says the
researcher edited it after the Critic declined and that the Critic didn't
review the edited text, and no sentence passes release criteria.

**When you're unsure:** read the Critic's issues first. If they're about
wording (an overclaim, a superlative, a figure not tied to an excerpt),
`human_edit` lets you fix exactly that. If you agree with the evidence but not
the Critic, `accept_flagged` keeps everything visible and labeled.

### Retraction (`retraction_after_use`)

**What it means.** A retracted source was found. It was excluded before
tiering, so it never counts toward a grade. The report lists it under excluded
sources with `RETRACTED`. This card doesn't block the report.

| Choice | What happens |
|---|---|
| `regrade` | Records your review and regrades the claims. |

**When you're unsure:** `regrade` is the only choice. Use it to confirm you've
seen the retraction and keep the card queue clear.

### Less common cards

| Card | What it means | Choices |
|---|---|---|
| `ambiguous_or_out_of_scope` | The question asks for personal, licensed, or confidential material. Opens before any plan is made. | `clarify`, `narrow`, or `cancel`. Each one ends this run with no finding; rephrase and start a new run. |
| `disputed_tier` | The Critic proposed a tier that code rejected. Holds the run. | `confirm` keeps the code's tier. `reverse` sets the tier you choose; it needs `--tier` (for example, `--tier T2`). |
| `suspect_content` | Retrieved text looked like injected instructions, hidden characters, or an encoded payload, so it was quarantined. Doesn't block. | `release` admits the source. `exclude` excludes it. |
| `policy_or_privacy` | Licensed or non-public material was excluded. Doesn't block. | `remove` or `confirm_public`. Both record your review. |

**Next:** [Reading your report](reading-reports.md).
