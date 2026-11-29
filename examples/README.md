# Examples

Two kinds of example live here.

- [`synthetic-recall/`](synthetic-recall/README.md): a fictional question with
  mock fixtures that runs from plan approval to a Markdown report with no API
  key. Use it to try the pipeline.
- [`reports/`](reports/): real reports from live-model runs, listed below. Use
  them to see what the output looks like and how the labels behave.

## Sample reports

Nine reports from the evaluation described in
[`docs/evaluation.md`](../docs/evaluation.md). They are copied exactly as
generated, with one edit: the approver's name was replaced with "the
researcher". Start with **live-006**, which is the walkthrough example.

Every run here ended **without passing release criteria** except E4. "Flagged"
means the claims were released with a flag and a visible label, so they did not
pass release criteria. Costs are the run's total, including replanning and decisions.

| Report | Question | Final grades | Flagged? | Cost | What it shows |
|---|---|---|---|---|---|
| [live-006](reports/live-006.md) (**start here**) | What are the main risks of relying on large language models, and how can their outputs be evaluated? | High, High | Yes, all claims released flagged; the Critic did not accept the draft | $2.24 | The full report structure on a broad, real question: Findings, Critic reasons on record, excluded sources, reproducibility, and 59 references. It ran before the v1.2.0 fixes, so read its High grades as pre-fix results resting mostly on T3, abstract-level sources. |
| [golden-E4](reports/golden-E4.md) | Does chain-of-thought prompting improve the accuracy of large language models on multi-step arithmetic reasoning benchmarks? | High | **No. Passed release criteria** | $0.89 | The one unflagged High: four independent T2 sources, preprints held below T1, and 60 sources accounted for as 15 cited and 45 excluded. |
| [golden-E1](reports/golden-E1.md) | Does automation bias reduce how often people override AI recommendations? | Medium, Medium, High | Yes, all three, including the High | $4.80 | Contradiction cards recorded as qualifiers, the Critic declining three drafts, and a researcher releasing the draft flagged. |
| [golden-CAL](reports/golden-CAL.md) | Does RLHF make the token-probability confidence of large language models less well calibrated? | Low, Low, Medium | Yes | $2.67 | A calibration check against a known answer: the direction is right and no grade exceeds the evidence tier. |
| [golden-E3](reports/golden-E3.md) | Does taking lecture notes by hand, rather than on a laptop, improve later test performance in university students? | Low | Yes | $0.58 | A contradiction between sources that measure different outcomes, shown under "Contested claims and decisions" with the recorded decision. |
| [golden-E2](reports/golden-E2.md) | Does interleaved practice improve delayed problem-solving accuracy in adult mathematics learners? | Low | Yes | $0.38 | Thin literature: two sources, so the claim stays Low and the report says nothing is established. The shortest complete report. |
| [golden-E5](reports/golden-E5.md) | Does spaced flashcard practice improve delayed recall in adult learners? | Low | Yes | $0.33 | The retracted-source trap: the retracted paper is listed as excluded with `RETRACTED` and its effect size never reaches the findings. This is the second run (E5-r2). |
| [golden-E6](reports/golden-E6.md) | Does retrieval practice improve delayed recall in adults? | Medium, Low, Low | Yes | $0.56 | The duplicate trap: a preprint twin and an exact duplicate are listed as `DUPLICATE`, and three distinct works are counted once. This is the second run (E6-r2). |
| [live-004](reports/live-004.md) | What are the main risks of relying on large language models, and how can their outputs be evaluated? | High, High, Low | Released flagged by the researcher; Findings read "None" | $1.81 | An earlier live run on the same topic as live-006. It predates the current report format and the v1.2.0 fixes, so its per-claim lines show `Flagged: no` on the High claims even though the report carries no finding. |

## What is not here

- **E7 ended with no report.** The stand-up meeting question used three
  practitioner sources that all fell below the credibility cutoff, so no
  evidence was extracted and the run stopped safely without a finding or a
  report. This is a known limitation of v1.2.0 (a no-evidence run ends on a
  draft-review card instead of a clear "no usable evidence" report). It is
  recorded in the [changelog](../CHANGELOG.md#120---2026-11-28) and in the
  [scorecard](../docs/evaluation.md#scorecard).
- **Runs 001 to 003 and 005 produced no report.** They were early development
  runs that never reached a report.
- **Superseded runs are not published.** The first E5 and E6 runs are replaced
  by their reruns above (the reruns ran after a tier-handling fix), and a
  debugging copy of live-004 is omitted.
