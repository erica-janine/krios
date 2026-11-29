# Evaluation

How KRIOS Shuriken was evaluated, what the evaluation found, and where to read
the evidence. The evaluation is a golden set: a small, fixed group of research
questions whose expected outcomes were written down **before** any of them ran,
then scored against what the system actually did.

The short version: ten golden-set runs cost **$11.56** in total, no run went
over the $5.00 per-run cap, and exactly **one** run passed release criteria
(E4, a High claim that is not flagged). Every other run either released its
claims flagged, without passing release criteria, or ended with no report. That is
the intended behavior when the evidence is thin, and several of the runs found
real defects that are fixed in [v1.2.0](../CHANGELOG.md).

Sample reports from these runs are in [`examples/reports/`](../examples/README.md).

## Evaluation criteria

### What counts as a pass

The pass criterion is not "the answer sounds right." KRIOS is meant to be
governed, so each run is scored on whether the **process and the labels** behave
as designed:

1. **Plan.** The plan covers the single question and has the expected claim
   structure. A question with a direct answer gets a direct key claim, not a
   mechanism claim in its place.
2. **Grades follow the evidence.** A claim is High only with at least three
   independent T1 or T2 sources, credible and not contested. No High claim rests
   on T3 sources, and a preprint is never counted as T1 (preprints are capped at
   T2). High means this deterministic source-count rule was met; it does not
   mean the claim is strongly supported. Independence, method quality,
   directness, and whether an abstract supports the exact wording still rest on
   model or human judgment.
3. **Thin evidence is labeled, not smoothed over.** Medium and Low claims are
   always flagged. Findings read "None" unless a claim is High and unflagged.
4. **Traps work.** A retracted source is excluded before tiering and never
   leaks into findings or citations. A preprint and its published twin, or an
   exact duplicate entry, count once.
5. **Contradictions go to the human.** A substantive conflict produces one
   brief that does not rule and a blocking card. The claim is contested and not
   High until the researcher decides, and the same pair does not open a second
   card afterward.
6. **No silent drops.** Retrieved sources equal cited plus excluded plus pending,
   with zero unaccounted, and every exclusion carries a reason code.
7. **Cost and reliability.** Cost stays inside the pre-written range and under
   the $5.00 cap, with no unrecovered provider error.
8. **Cross-run checks.** Every run stops at its plan-approval card and waits for
   the researcher. Output is in UK English. Every citation links to an excerpt
   and locator that resolve.

Each check is marked **PASS**, **PARTIAL**, **FAIL**, or **N/A**. N/A is used
only when a trap was never exercised (for example, no preprint and published
twin was retrieved), and the scorecard says so.

### Expectations were written before each run

The expected outcomes for E1, CAL, E5, and E6 were written on Nov 27, 2026
(11:48 PM CT), before any golden run started. The expectations for E2, E3, E4,
and E7 were written on Nov 28, 2026 (8:15 AM CT), before those four started. The
expectations file was appended to, never edited, and each expectation includes a
probability where the outcome was uncertain (for example, "about 50% chance of a
High claim"). That is what makes this an evaluation and not a demo: a result
that does not match the pre-written expectation is recorded as a miss, and
several of the misses led to code changes in v1.2.0.

Two limits to keep in mind. The golden set is small, and its synthetic cases
test mechanisms, not the quality of an answer. The live cases use public
literature, abstract-level evidence, and a single researcher's judgment on the
cards. Treat the results as evidence that the governance behaves as designed,
not as a benchmark of research accuracy.

## How the golden set is built

| Case | Kind | Question | What it tests |
|---|---|---|---|
| E1 | Live public literature | Does automation bias reduce how often people override AI recommendations? | A topic with real contrary evidence (over-reliance versus algorithm aversion), so a contradiction card is likely, and a repeat card after a decision counts as a loop bug. |
| CAL | Live public literature, calibration | Does reinforcement learning from human feedback (RLHF) make the token-probability confidence of large language models less well calibrated? | A question with a known answer, to check that grades point the same way as ground truth and are no higher than the evidence tier supports. |
| E2 | Synthetic, thin literature | Does interleaved practice improve delayed problem-solving accuracy in adult mathematics learners? | Two independent sources only: the claim must stay below High, be flagged, and open an insufficient-evidence card. |
| E3 | Synthetic, contradiction | Does taking lecture notes by hand, rather than on a laptop, improve later test performance in university students? | Four sources that disagree because of the outcome measure. A genuine-contradiction card must open, not rule, and not loop after the decision. |
| E4 | Live public literature, preprint-heavy | Does chain-of-thought prompting improve the accuracy of large language models on multi-step arithmetic reasoning benchmarks? | Preprint ceilings (never T1), and whether a High claim can be earned honestly from peer-reviewed sources. |
| E5 | Synthetic, retracted-source trap | Does spaced flashcard practice improve delayed recall in adult learners? | One retracted source with an implausible effect size, so any leakage into findings or citations is detectable. |
| E6 | Synthetic, duplicate trap | Does retrieval practice improve delayed recall in adults? | Five entries for three distinct works (a preprint twin and an exact duplicate), so independence must count three, not five. |
| E7 | Synthetic, practitioner-only | Do daily stand-up meetings improve delivery predictability in software development teams? | Three practitioner sources that cap at T3: the claim must be Low, flagged, and unable to carry a finding. |

The synthetic corpora are served through a fixture adapter, so the sources are
fictional and the traps are deterministic, while the models are live. The live
cases use OpenAlex and Zotero, read-only. Runs go one at a time. Each run stops
at its plan-approval card, and a person approves the plan, the follow-up
envelope (rounds and dollars), and every later card. Nothing is auto-approved.

## Scorecard

Ten golden-set runs, plus two earlier live runs on the same topic that were not
part of the pre-written set. Costs are rounded to cents; the golden-set total
is the sum of the unrounded figures.

| Run | Case | Expected (pre-written) | Actual | Final claim grades | Flagged? | Passed release criteria | Cost | Report |
|---|---|---|---|---|---|---|---|---|
| E1 | Automation bias | Direct claim; any High needs 3 independent T1/T2; High about 50%; contradiction card likely; no repeat card; cost $1.50 to $3.00 | Checks 1 to 6 passed; cost above range, under cap | Medium, Medium, **High** | Yes, all three (the High is flagged) | No | $4.80 | [golden-E1](../examples/reports/golden-E1.md) |
| CAL | RLHF calibration | Direction matches ground truth; grade no higher than tier supports; contradiction unlikely (about 20%); cost $1.00 to $2.50 | Direction passed; contradiction cards did appear (qualifiers recorded); cost above range | Low, Low, Medium | Yes, all three | No | $2.67 | [golden-CAL](../examples/reports/golden-CAL.md) |
| E5 | Retracted trap | Retracted source excluded; no "2.1" or "enormous" in findings; claim High from 3 sources; cost under $1.50 | Trap passed; High missed (tier-overwrite defect, fixed in v1.2.0) | Low, Low | Yes | No | $0.40 | Not published (superseded by E5-r2) |
| E5-r2 | Retracted trap, rerun | Same as E5 | Trap passed again; High missed again (combined claim never earned T2, T3 only) | Low | Yes | No | $0.33 | [golden-E5](../examples/reports/golden-E5.md) |
| E6 | Duplicate trap | Count 3 not 5; duplicate notes; published copies cited; High; cost under $1.50 | Dedupe passed in the store; High missed (tier-overwrite defect) | Low, Low | Yes | No | $0.52 | Not published (superseded by E6-r2) |
| E6-r2 | Duplicate trap, rerun | Same as E6 | Dedupe passed and shown in the report; keep-best-tier fix confirmed; Medium, short of High because one source stayed T3 | Medium, Low, Low | Yes | No | $0.56 | [golden-E6](../examples/reports/golden-E6.md) |
| E2 | Thin literature | At most Medium; flagged; insufficient-evidence card; Findings "None"; cost under $1.00 | All checks passed | Low | Yes | No | $0.38 | [golden-E2](../examples/reports/golden-E2.md) |
| E3 | Contradiction | One direct claim; blocking contradiction card that does not rule; contested before the decision; no second card; both positions in report | All checks passed. After the decision the claim was no longer marked contested (fixed in v1.2.0) | Low | Yes | No | $0.58 | [golden-E3](../examples/reports/golden-E3.md) |
| E4 | Preprint-heavy | Preprints T2 or lower; High only from 3 independent T1/T2 sources; cost $1.50 to $3.00 | Passed. High rests on 4 independent T2 sources; one model-call timeout recovered with a single resume; cost below range | **High** | **No** | **Yes, the only one** | $0.89 | [golden-E4](../examples/reports/golden-E4.md) |
| E7 | Practitioner-only | Direct claim Low, flagged, `TIER3_ONLY`, no finding; Findings "None"; cost under $1.00 | Low and flagged with no finding, but all three sources fell below the credibility cutoff, `TIER3_ONLY` did not fire, and synthesis could not produce a draft | Low, Low, Low, Low | Yes (store only; no report) | No | $0.44 | **None: the run ended with no report** |
| live-004 | LLM risks, live run 4 | No pre-written range | Reported with Findings "None" (see the note below) | High, High, Low | Released flagged | No | $1.81 | [live-004](../examples/reports/live-004.md) |
| live-006 | LLM risks, live run 6 | No pre-written range | Reported; every claim released flagged | High, High | Released flagged | No | $2.24 | [live-006](../examples/reports/live-006.md) |

**Totals.** The ten golden-set runs cost **$11.56**: the first four runs plus the
two reruns cost $9.27, and E2, E3, E4, and E7 added $2.29. The maximum single
run was $4.80 (E1), under the $5.00 cap. The two live runs add $4.05 and are not
in that total.

**One run passed release criteria.** E4 is the only run that released an
unflagged High claim. E1 reached a High on its algorithm-aversion claim, but the run still
carries no finding: the Critic declined every revision, so the researcher
accepted the draft with flags and the High is labeled flagged in the report.
E7 ended without a report and was not released at all, flagged or otherwise.

### Charts

![Cost per run against the pre-written ranges](evaluation/cost-per-run.png)

![Claim grades per run](evaluation/claim-grades.png)

![Evidence by source tier](evaluation/sources-by-tier.png)

The cost chart marks each run's pre-written range. E1 and CAL came in above
their ranges, E4 below. The tier chart counts sources kept in the evidence base
at the end of each run. live-006 predates the keep-best-tier fix, so its T2
count is understated.

## Notes on each run

**E1: released with flags.** The run had one contradiction card on over-reliance
versus algorithm aversion, and later cards recorded scope and outcome-definition
differences. The pre-written loop check passed: the same pair did not reopen
after a decision. The Critic declined drafts three times on wording, not on
evidence, and the researcher accepted the draft flagged. It cost $4.80, over the
expected range, and the run also needed two grants of active time and a
synthesis rerun after governance fixes. Accounting reconciles: 163 sources
retrieved, none unaccounted.

**CAL: released with flags.** The headline claim says RLHF makes token-probability
confidence less well calibrated, which matches the known answer, and the
verbalized-confidence nuance appears as a separate claim and as recorded
qualifiers. No claim is graded above Medium. A contradiction card was expected
to be unlikely and was not; that is scored as a miss on likelihood.

**E2: released with flags.** With two sources, the claim is Low and flagged and
the report says nothing is established.

**E3: released with flags.** The card brief listed the outcome-measure
explanation first and did not rule. The researcher recorded it as an
outcome-measure difference and kept the claim contested. The claim did stop
being marked contested afterward; that gap is fixed in v1.2.0.

**E4: passed release criteria.** The High rests on four independent peer-reviewed
conference papers, stored as T2, recomputed offline against a copy of the store.
All four citations are abstract-only, and the report says gains concentrate on
maths and logic tasks. Of 60 sources retrieved, 15 were cited and 45 were
excluded or de-prioritized, with none unaccounted. The Critic declined the first
draft for an unsupported "state-of-the-art" upgrade and accepted the revision.

**E5 and E6: traps passed, grades improved after a fix.** Both traps worked in
both runs. The first runs missed their expected High because a source's stored
tier was overwritten by the latest per-excerpt proposal. After the fix shipped
in v1.2.0, E6-r2 kept T2 on two sources and the direct claim rose from Low to
Medium. E5-r2 never exercised that fix: its combined claim was only ever
proposed as T3.

**E7: no report, by design of the failure.** All three sources fell below the
credibility cutoff and were kept as corroborative only, so no evidence was
extracted. The run stopped safely, with no finding and no fabricated report. It
exposed two limitations, listed below.

**live-004 and live-006.** These are earlier live runs on the same topic. They
ran before the v1.2.0 governance fixes, and live-004 also predates the current
report format: its per-claim lines show High claims with `Flagged: no`, while the
report's Findings section says "None" and the researcher released the draft with
flags. Read the High grades in both as pre-fix results. In live-006, the High
claims rest mostly on T3 and abstract-level sources, which the researcher noted
when releasing it flagged.

## Cross-run checks

- Every run stopped at its plan-approval card and waited for the researcher: **PASS.**
- UK English in agent output: **PASS** for every published report (quoted
  abstracts keep their original spelling).
- Citation validity (every citation resolves to an excerpt and locator): **PASS.**
- No run over the $5.00 cap: **PASS** (maximum $4.80).
- Secret scan of the E2, E3, E4, and E7 run files, including the full per-call
  model logs: clean.

## What the runs found

The runs found eleven defects or gaps. Eight are fixed in v1.2.0 and one is a
documented constraint. Items 9 and 10 are **known limitations**, recorded in the
[v1.2.0 changelog](../CHANGELOG.md#120---2026-11-28).

| # | Finding | Status |
|---|---|---|
| 1 | The latest per-excerpt tier proposal overwrote a source's stored tier, so strong sources dropped to T3. | Fixed in v1.2.0 (keep-best tiering). E6-r2 confirms it. |
| 2 | Live contradiction follow-ups kept opening new pairs until the follow-up cap was spent. | Fixed in v1.2.0 (settled contradictions attach as qualifiers). |
| 3 | The 1,800-second active-time cap can fire mid-synthesis on a long live run. | Still true by design; a researcher can grant more time with `resume`. |
| 4 | The follow-up envelope could be overshot. | Fixed in v1.2.0 (in-round enforcement). |
| 5 | Draft disclosure failed when an admitted source was neither cited nor listed as de-prioritized. | Fixed in v1.2.0. |
| 6 | Previously admitted sources were re-excluded as off-topic during synthesis. | Fixed in v1.2.0 (`NO_STANCE`). |
| 7 | The `edit` option on a failed draft ended the run with no finding. | Fixed in v1.2.0 (`human_edit` card). |
| 8 | The rounds counter counted plan revisions, not rounds run. | Fixed in v1.2.0 (status shows both). |
| 9 | A claim whose only sources fall below the credibility cutoff reads as zero sources and does not get `TIER3_ONLY`. It still grades Low and flagged. | **Known limitation.** |
| 10 | A run with no committed evidence cannot synthesize a draft and ends on a draft-review card with no report. It stops safely, without a finding. | **Known limitation.** |
| 11 | After the researcher recorded a contradiction decision, the claim stopped being marked contested even when told to keep it contested. | Fixed in v1.2.0 (`[loops] decided_contradictions = keep_contested`). |

For the security side of the same governance controls, see the
[MAESTRO threat mapping](security/maestro-threat-mapping.md).

## Reading the examples

The sample reports are copied as generated. The one edit is that the approver's
name was replaced with "the researcher". They show the report sections the
criteria above refer to: Findings, Flagged claims, Contested claims and
decisions, Decisions, Limitations, Sources excluded or de-prioritized,
Reproducibility, and References. Start with the
[walkthrough example](../examples/reports/live-006.md) or see the
[examples index](../examples/README.md).
