# Reading your report

**What you'll learn:** what tiers and grades mean in plain language, what High
does and doesn't tell you, what "passed release criteria" means, and how to
follow one claim back to its sources.

## The two labels on everything: tier and grade

Every **source** gets a tier, which says what it's allowed to do:

| Tier | What it is | Can it count toward a High? |
|---|---|---|
| T1 | Peer-reviewed research | Yes, if it's credible and independent |
| T2 | Institutional research with a disclosed method (regulators, standards bodies, official inquiries, major analyst houses). Preprints and working papers are capped at T2 | Yes, if it's credible and independent |
| T3 | Practitioner cases and reporting | No. It corroborates, but it's never load-bearing on its own |

Code sets a ceiling from the source's metadata (only peer-reviewed work reaches
T1). The Extractor-Evaluator proposes a tier, the Critic challenges load-bearing
tiers, and code accepts only a tier at or below the ceiling. Each source also
gets a credibility score from 0 to 1, computed by code. A source below the 0.6
cutoff is demoted to corroborative (`BELOW_CUTOFF`), whatever its tier.

Every **claim** gets a grade:

| Grade | Rule | What it means for you |
|---|---|---|
| High | At least 3 independent T1 or T2 supporting sources, each with credibility of at least 0.6, and the claim isn't contested | Met the source-count rule. The only grade that can pass release criteria |
| Medium | 2 independent load-bearing sources, or 3 with a bounded contradiction | Always shown with a flag |
| Low | A single source, a conceptual claim, or a contested claim | Always shown with a flag |
| Low-Med | Reaches the Medium count only through forecast or secondary sources | Never relied on for a finding |

"Independent" means sources from the same independence group count once. A
preprint and its published version, or an exact duplicate, count once
(`DUPLICATE`).

## What High really means

**High means the claim met the source-count rule. It doesn't mean the claim is
strongly supported.** The rule is deterministic: code counts independent,
credible T1/T2 supporting sources and checks that the claim isn't contested.
What the count can't tell you still rests on model or human judgment:

- whether the sources are truly independent,
- the quality of each study's method,
- how directly each source addresses the claim, and
- whether an abstract supports the claim's exact wording.

So treat High as "this passed a strict, auditable bar," then check the evidence
trail yourself before you rely on it.

## "Passed release criteria" and flagged claims

A claim **passed release criteria** when it's graded High and isn't flagged.
That can only happen in a draft the Critic accepted. These are the only claims a
report presents as findings without a flag. When none qualify, Findings reads
"None." (unless you released the draft flagged, in which case the flagged claims
are listed there with a label).

A claim is **flagged** when it's Medium, Low, or Low-Med, or when you released
a draft the Critic didn't accept (`accept_flagged`), or when you edited it
yourself (`human_edit`). A flagged High is still flagged: it met the
source-count rule, but the review didn't clear it, so it hasn't passed release
criteria.

In the published evaluation of ten runs, exactly one run passed release
criteria ([golden-E4](../../examples/reports/golden-E4.md)). Every other run
released its claims flagged or ended with no report. That's the intended
behavior when evidence is thin, not a malfunction.

> [!NOTE]
> **Wording in the report itself.** The report's own text still uses some
> earlier wording. Its "How to read this report" key says "A High claim can
> carry a finding," and a flagged release says the claims "are not official
> findings." Read "official finding" as "passed release criteria," and read
> High as "met the source-count rule." Changing this wording is proposed in
> [issue #50](https://github.com/erica-janine/krios/issues/50).

## The sections of a report

| Section | What to look for |
|---|---|
| Question | Your question, exactly as asked |
| Approved plan | The plan version and content hash, the Critic's review, and the Critic's reasons if it declined. Any `uncovered_question_parts` appear here |
| How to read this report | A short key to tiers and grades |
| Findings | Each claim with its grade, whether it's contested, whether it's flagged, the synthesized text, and its citations. When you released a draft flagged, a note at the top says so and every claim is labeled flagged |
| Flagged claims | Claims shown only with a flag |
| Contested claims and decisions | Contradictions and the decision you recorded |
| Decisions | Every reason you gave, in order |
| Limitations | What the evidence can't establish, including searches that didn't run |
| Sources excluded or de-prioritised | Every source that wasn't cited, with its reason code, plus an accounting line |
| Reproducibility | The run id, policy version, LLM mode, and the model configured for each role |
| References | Each cited source once, with the evidence ids that cite it |

## Following one claim back to its sources

Here's the evidence trail for the single claim in the free mock run. You can
follow the same trail in any report.

**1. Start at the claim.** Under Findings:

```text
### A synthetic practice improves recall.

Claim id: `claim-plan-1-0`

- Grade: High
- Contested: no
- Flagged: no
```

The claim is High and unflagged, and the Approved plan section says
`Critic review: accepted.`, so this claim passed release criteria.

**2. Read each citation line.** Each one gives the evidence id, the source's
tier, the locator, the author, year, and title, the DOI and link, and the
verbatim excerpt:

```text
- id-0006 (T1, p. 2) — Synthetic, 2024, "Synthetic study s1", doi:synthetic:10.0000/s1, [link](https://synthetic.example/s1): "The synthetic result held."
```

Ask yourself whether the excerpt actually supports the claim's wording. In live
reports, many locators are `Abstract`: Shuriken extracts evidence from
abstracts, not full papers (see
[Where your sources come from](tools-and-approaches.md)).

**3. Match it in References.** Each cited source is listed once, with the
evidence ids that cite it:

```text
1. A. Synthetic (2024). *Synthetic study s1*. Synthetic Journal. Tier: T1. DOI: synthetic:10.0000/s1. Link: <https://synthetic.example/s1>. Evidence IDs: id-0006.
```

**4. Check what was left out.** Excluded sources carry a reason code, and the
accounting line shows that nothing was silently dropped:

```text
- rx | "Synthetic study rx" | excluded | RETRACTED | doi:synthetic:10.0000/rx, [link](https://synthetic.example/rx)

Retrieved: 4. Cited: 3. Excluded or de-prioritised: 1. Unaccounted: 0.
```

`Unaccounted` should always be 0.

**5. Open the source.** Follow the DOI or link and read the passage yourself.
That's the step only you can do.

For a real example that passed release criteria, read
[golden-E4](../../examples/reports/golden-E4.md): its High claim rests on four
independent T2 sources, and of 60 sources retrieved, 15 were cited and 45 were
excluded or de-prioritized, with none unaccounted. For a broad question released
flagged, with the Critic's reasons on record, read
[live-006](../../examples/reports/live-006.md). The
[examples index](../../examples/README.md) describes all nine sample reports.

## The HTML report

`krios report --html` writes `report.html`, a single self-contained page (inline
styles and script, no external assets) built from the same data as the
Markdown. It's handy for filtering citations by tier or claim and excluded
sources by status or reason.

**Next:** [Curating your results](curating.md).
