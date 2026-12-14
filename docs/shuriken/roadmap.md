# What's coming

**What you'll learn:** where to follow planned changes to Shuriken.

Planned work is tracked on the
[roadmap milestones](https://github.com/erica-janine/krios/milestones), grouped
by target release, and on the [issues page](https://github.com/erica-janine/krios/issues).
Those are the up-to-date sources; this page lists only a few items, so it
won't go stale.

A few items a new researcher may care about:

- **Zotero write-back.** Today KRIOS only reads from Zotero. Saving admitted
  sources back to a Zotero library, with your approval each time, is planned
  ([issue #28](https://github.com/erica-janine/krios/issues/28)).
- **More reference libraries.** Connecting a personal reference store beyond
  Zotero, such as Mendeley, EndNote, or Paperpile, or a BibTeX, RIS, or CSL
  JSON file, read-only by default
  ([issue #34](https://github.com/erica-janine/krios/issues/34)).
- **Clearer confidence labels.** High means only that the source-count rule was
  met. Separate indicators for corroboration, evidence quality, and access depth
  are planned ([issue #16](https://github.com/erica-janine/krios/issues/16)).
- **Redacting `state.json`.** Scrubbing retrieved text in the run's saved
  state the same way the logs are scrubbed
  ([issue #21](https://github.com/erica-janine/krios/issues/21)).
- **Fixes for today's known limitations.** Claims backed only by below-cutoff
  sources ([issue #19](https://github.com/erica-janine/krios/issues/19)) and
  runs with no evidence ([issue #18](https://github.com/erica-janine/krios/issues/18))
  are both planned.
- **Provenance of external lookups** ([#36](https://github.com/erica-janine/krios/issues/36)): log each OpenAlex, Crossref and Zotero response with a hash, so a run can prove what KRIOS saw.
- **Cross-run evidence store** ([#37](https://github.com/erica-janine/krios/issues/37)): reuse earlier grades and sources, re-validated under the current policy.
- **Report wording.** The report still says "official findings" in places. A
  neutral replacement is proposed in
  [issue #50](https://github.com/erica-janine/krios/issues/50).
- **Checking the Critic against a second reader.** Measuring how often a second
  researcher agrees with the Critic after reading the same excerpts
  ([issue #49](https://github.com/erica-janine/krios/issues/49)).
- **This runbook as a published website.** The pages are built with MkDocs in
  the repository. Publishing them on GitHub Pages is still planned
  ([issue #29](https://github.com/erica-janine/krios/issues/29)).

What changed in each released version is in the
[changelog](../../CHANGELOG.md), and releases are on the
[Releases page](https://github.com/erica-janine/krios/releases).
