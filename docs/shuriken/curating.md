# Curating your results

**What you'll learn:** how to take the sources from a run into your own
library today, and how to decide what to keep, re-check, and cite.

## KRIOS and Zotero today

KRIOS can **search** a Zotero library (set `ZOTERO_API_KEY` and
`ZOTERO_LIBRARY_ID`, and `ZOTERO_LIBRARY_TYPE=group` for a group library). It
only reads. **KRIOS does not write to Zotero today.** A Zotero item on its own
usually lands at T3; see [Tools and approaches](tools-and-approaches.md#zotero-your-own-library-read-only)
for why. Saving results back to a
Zotero library is planned; follow
[issue #28](https://github.com/erica-janine/krios/issues/28) and the
[roadmap milestones](https://github.com/erica-janine/krios/milestones).

## Taking sources into your library (manual, for now)

Everything you need is in the run folder:

- **References** in `report.md` lists each cited source once, with authors,
  year, title, venue, tier, DOI, link, and the evidence ids that cite it.
- **Sources excluded or de-prioritised** lists everything that wasn't cited,
  with a DOI or URL and a reason code.
- **`report.html`** has the same data with filters by tier, claim, status, and
  reason, which makes it easier to pick out, say, only the T1 sources.

A simple workflow:

1. Open the References section and copy the DOIs of the sources you want.
2. Add them to your reference manager by DOI (Zotero's "Add Item by
   Identifier" works well for this).
3. In each item's notes, record the run id (from Reproducibility), the claim id,
   the evidence id, the tier, and the excerpt. That keeps the evidence trail
   with the source.
4. Keep `report.md` and `state.json` with your notes. They're kept even after
   `krios prune-logs` removes old logs.

## What to keep, re-check, and cite

**Keep** the sources behind claims that passed release criteria, and the
sources behind flagged claims you still find useful, labeled as such.

**Re-check before you cite:**

- **Abstract-only evidence.** A locator of `Abstract` means the excerpt came
  from the abstract. Read the full paper before you lean on it.
- **T2 preprints.** Preprints are capped at T2. Check whether a peer-reviewed
  version now exists.
- **Contested claims.** Re-read both sides and your own recorded decision.
- **High claims.** High means the claim met the source-count rule. Check
  independence, method quality, and whether each source supports the exact
  wording.

**Cite the original source**, not the KRIOS report. The report tells you
where the evidence is; the paper is the evidence. When the report's wording and
the paper differ, the paper wins.

**Don't cite** anything listed as excluded with `RETRACTED`, and treat
`UNVERIFIABLE`, `NO_TEXT`, and `BELOW_CUTOFF` sources as leads to follow up,
not as support.

**Next:** [When things go wrong](troubleshooting.md).
