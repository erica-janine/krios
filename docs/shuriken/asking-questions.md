# Asking a good question

**What you'll learn:** what makes a question researchable, how to read the
plan-approval card, and how to approve, edit, or reject a plan.

## What makes a question researchable

Shuriken does its best work on one clear question that the published literature
can answer directly. Before you run, check three things:

- **Scope.** Name the population, the intervention or factor, and the outcome
  you care about. "Does spaced flashcard practice improve delayed recall in
  adult learners?" is easier to research than "Is spaced practice good?"
- **Parts.** Shuriken splits your question into parts and checks that the plan
  covers each one. "What are the main risks of X, and how can its outputs be
  evaluated?" has two parts, and the plan has to cover both.
- **A direct answer.** At least one key claim in the plan should state the
  answer to your question, not a side branch such as a mechanism, a moderator,
  or a condition.

Questions that ask for personal, licensed, or confidential material are out of
scope. Shuriken works from public sources and stops at an
`ambiguous_or_out_of_scope` card before it plans (see [cards](cards.md)).

## How the plan is made

`krios run` asks the Researcher for candidate plans and has the Critic score
them. The search is bounded in code: depth 2, beam 2, at most 9 plans, 25 calls,
and 180 seconds (`[plan_search]` in `config/policy.toml`). The best plan that
clears the acceptance threshold is **frozen** and hashed. If no plan clears the
threshold, the run stops at a `budget_or_cap` card with no finding.

No search runs until you approve the frozen plan.

## Reading the plan-approval card

`krios status --run-dir RUN` shows the plan's version, hash, and scope, the
claims it will test, and the open `plan_approval` card. Two warnings are worth
knowing:

- **`uncovered_question_parts`.** The plan leaves part of your question
  uncovered. Status prints the missing parts on the plan line and on the card,
  and the report lists them under the approved plan. You can still approve; the
  warning is there so the gap is visible.
- **`direct_answer_missing`.** No key claim directly answers the question. The
  card reads: "Warning: no key claim directly answers the question
  (direct_answer_missing). Each key claim is framed as a side branch (a
  mechanism, moderator, condition, or secondary point) or leaves out core terms
  of the question. Consider editing the scope so one key claim states the
  answer." It's a flag, not a block.

A third warning appears when the plan names a source that isn't configured (for
example, OpenAlex with no `OPENALEX_MAILTO`). With the shipped setting
`missing_adapter = "block"`, approval is refused until you configure that source
or reject the plan.

## Your three choices

The plan-approval card offers `approve`, `edit`, and `reject`. Each needs a
reason.

### Approve

```bash
krios approve-plan --run-dir RUN --reason "Scope is right"
```

`krios approve-plan` is the usual way to approve. `krios decide --card CARD
--choice approve` does the same thing. Either can also pre-approve follow-up
rounds; see [the walkthrough](walkthrough.md#follow-up-rounds-and-budgets).

### Edit the scope

```bash
krios decide --run-dir RUN --card CARD --choice edit \
  --scope "public scholarly sources on risks and on how outputs are evaluated" \
  --reason "The question also asks how outputs are evaluated"
```

When the new scope differs by more than whitespace, the default is to
**replan**: the Researcher writes a new plan under that scope, the plan version
and hash change, and you get a new approval card. To change only the scope
wording and keep the queries and claims as they are, add `--edit-mode text`:

```bash
krios decide --run-dir RUN --card CARD --choice edit --edit-mode text \
  --scope "public scholarly sources from 2020" \
  --reason "Keep the queries and narrow the years"
```

A scope that only differs in whitespace is refused with "A plan change requires
a different scope or different queries."

### Reject

```bash
krios decide --run-dir RUN --card CARD --choice reject \
  --reason "Wrong question; I'll rephrase it"
```

Rejecting ends the run with no finding. Start again with a new `krios run` and
a new `--run-dir`.

**Next:** [Your first live run, step by step](walkthrough.md).
