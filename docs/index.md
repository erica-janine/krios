# KRIOS

**KRIOS** is governed research intelligence: AI assistance for research where
every claim traces back to an exact excerpt, and a person stays responsible for
the judgment calls. **Shuriken** is its evidence-governed, multi-agent research
system. You give it a question. It plans, searches public scholarly sources,
reads, grades, drafts, and writes a report, and it stops and asks you whenever
the evidence is thin, contested, or needs a decision.

KRIOS is a draft research tool, not an answer engine. Treat its reports as
evidence-backed starting points that you check, not as verdicts.

## Start here

- **New to Shuriken?** Read [Get started](shuriken/index.md). It explains what
  Shuriken does, sets you up, and walks you through a free practice run that
  needs no API keys.
- **Ready for a real question?** Follow [Your first live run](shuriken/walkthrough.md).
  Live runs call paid APIs, with a hard ceiling of US$5.00 per run.
- **Looking up a command, flag, or reason code?** Open the
  [Reference](shuriken/reference.md).

## The Shuriken runbook

| Page | What it covers |
|---|---|
| [Get started](shuriken/index.md) | What Shuriken does, install, and a free mock run |
| [Tools and approaches](shuriken/tools-and-approaches.md) | Sources, models, rules, and where a run stores things |
| [Asking a good question](shuriken/asking-questions.md) | Writing a question and checking the plan |
| [Your first live run](shuriken/walkthrough.md) | The step-by-step walkthrough, time, and cost |
| [When Shuriken stops and asks you](shuriken/cards.md) | Every decision card and its choices |
| [Reading your report](shuriken/reading-reports.md) | Tiers, grades, flags, and following a claim to its source |
| [Curating your results](shuriken/curating.md) | Taking sources into your own library |
| [When things go wrong](shuriken/troubleshooting.md) | Errors and what to do |
| [Reference](shuriken/reference.md) | Commands, flags, policy, reason codes, glossary |
| [What's coming](shuriken/roadmap.md) | Planned work |

## Developer documentation

- [Developer runbook](runbook.md): environment, secrets, tests, and mock and
  live question runs, from the maintainer's side.
- [Design summary](design.md): tiers, grading, and the governance rules.
- [Evaluation](evaluation.md): the golden set and the live runs.
- [Test catalog](testing.md): what each test checks.
- [MAESTRO threat mapping](security/maestro-threat-mapping.md): security
  controls mapped to a threat-modeling framework.

## Related systems

[Related systems](https://erica-janine.github.io/krios/related.html) compares
KRIOS with seven existing research tools. It is part of the project deck.
