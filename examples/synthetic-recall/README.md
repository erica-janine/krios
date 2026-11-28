# Synthetic recall scenario

A fictional question that runs from plan approval to a Markdown report.
The sources, excerpts, and model replies are synthetic. Nothing here is a
real citation, and the run does not need an API key.

The scripts include the depth-2 planning round (`plan:depth=2:parent=plan-1`)
and the synthesis round (`synthesize:revision=0`). One retrieved source is
retracted. The report lists it under excluded sources with `RETRACTED`. The
other three are fictional journal articles and support one High claim.

Evidence record ids for this fixture are stable: `id-0006`, `id-0007`, and
`id-0008`. They follow the plan-approval card, the approval decision, the
search log, the retraction status change, and the retraction decision card.

## Mock run

From the repository root, with the package installed:

```bash
krios run \
  --question "Does a synthetic practice improve recall?" \
  --run-dir runs/synthetic-recall \
  --fixtures examples/synthetic-recall/fixtures.json \
  --scripts examples/synthetic-recall/scripts.json
krios approve-plan --run-dir runs/synthetic-recall --reason "Scope is right"
krios report --run-dir runs/synthetic-recall
krios status --run-dir runs/synthetic-recall
krios replay --run-dir runs/synthetic-recall
```

Leave `KRIOS_LLM` unset, or set it to `mock`. `krios run` stops for approval
and does not search. `krios approve-plan` retrieves the fixture, grades the
claim, and writes `runs/synthetic-recall/report.md` when the draft passes.
`krios report` prints that report. It does not call a model.
`krios report --html` also writes `report.html` beside it.

`krios status` still shows an open retraction card. That card is a review
notice. It does not block the report. The excluded-sources section already
lists the retracted source.

The question string has to match the one above. The run id in the report
footer is a hash of that question, so a replay of the same question matches.
