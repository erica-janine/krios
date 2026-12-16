# Tools and approaches

**What you'll learn:** which outside services and AI models Shuriken uses and
what each one does and doesn't do, the ideas behind how Shuriken decides what
to trust, and where everything a run produces is stored, including what's safe
to share or delete.

This page explains the "why" behind the commands. You don't need it to run
your first question, but it will help you judge the results. For more depth,
see the [design summary](../design.md), the [evaluation](../evaluation.md), and
the [test catalog](../testing.md), which maps each governance rule to the test
that checks it.

> [!IMPORTANT]
> **Where your sources come from**
>
> - **Evidence is extracted from abstracts, not full papers.** The text the
>   Extractor-Evaluator reads for each source is the abstract from OpenAlex
>   (rebuilt from its word-position index), or the `abstractNote` field from
>   Zotero. When a source arrives with no abstract, Shuriken looks one up from
>   OpenAlex and then Crossref. Shuriken doesn't download or read PDFs or web
>   pages; a full-text retriever isn't built yet. That's why so many citation
>   locators read `Abstract`. Read the full paper before you rely on a claim.
> - **"DOI resolves" isn't a live check.** A source's `doi_resolves` flag
>   means OpenAlex (or a Crossref or OpenAlex lookup) returned a DOI for the
>   work. Shuriken trusts that record and doesn't visit doi.org to confirm the
>   link works. Click the DOI yourself before you cite it.

---

## Part 1: The tools

```mermaid
flowchart LR
    Plan[Approved plan: queries per source] --> OA[OpenAlex search]
    Plan --> Z[Zotero search, read-only]
    OA --> Gov[Governance code: dedupe, tier ceiling, credibility, retraction]
    Z --> Gov
    Gov -- no abstract or missing ids --> Res[Lookup: OpenAlex, then Crossref]
    Res --> Gov
    Gov --> EE[Extractor-Evaluator reads the abstract]
    EE --> Store[(evidence.sqlite)]
```

### OpenAlex: the main search

[OpenAlex](https://openalex.org) is a free, public index of scholarly works.
It's where most of your sources come from.

**What it does:**

- **Turns on only with a contact email.** OpenAlex's "polite pool" asks callers
  to identify themselves. Shuriken picks the address in this order: the
  `--openalex-mailto` flag, then the `OPENALEX_MAILTO` environment variable,
  then `retrieval.openalex_mailto` in `config/policy.toml` (which ships empty).
  Without a valid address, OpenAlex doesn't load. The address is sent to
  OpenAlex but never written to the run log.
- **Searches `/works`.** Each OpenAlex query in your approved plan becomes one
  read-only request to `https://api.openalex.org/works`. Shuriken asks for 10
  results per query, and the adapter never asks for more than 25 per page.
- **Ignores OpenAlex's ranking.** OpenAlex returns a relevance score, but it's
  unbounded and isn't a probability, so Shuriken discards it. Instead, code
  checks whether each work shares distinctive words with your approved scope.
  Generic academic words don't count. A work with no overlap is excluded as
  `OFF_TOPIC`.
- **Records the metadata:** title, authors, publication date, venue,
  publisher, DOI, the OpenAlex work id (a `W…` id), any published-version DOI,
  and the retraction flag.
- **Rebuilds the abstract.** OpenAlex stores abstracts as a word-position
  index. Shuriken rebuilds the plain text, and that's the text the
  Extractor-Evaluator reads.
- **Infers peer review.** OpenAlex doesn't say whether a work was peer
  reviewed, so Shuriken infers it. An article, review, or conference paper
  whose primary location is the published version, at a journal or conference
  source, counts as peer reviewed. A preprint or a submitted version doesn't.
- **Recognizes preprint servers.** A preprint on a known server counts as an
  indexed venue, which matters for credibility. The list is arXiv, bioRxiv,
  medRxiv, ChemRxiv, SSRN, PsyArXiv, SocArXiv, EarthArXiv, engrXiv, TechRxiv,
  OSF, Zenodo, Authorea, Research Square, and Preprints.org. An unknown
  repository is left unchecked rather than counted as a failed venue check.
- **Passes the retraction flag through.** A retracted work scores 0 for
  credibility and is excluded before tiering (`RETRACTED`).

**What it doesn't do:** OpenAlex doesn't decide anything. It doesn't tier,
grade, or admit sources, and its DOI isn't checked live (see the callout
above).

### Crossref and OpenAlex lookups: filling gaps

When a source has no abstract, or lacks an identifier Shuriken can verify,
code looks it up:

- **Missing abstract.** When OpenAlex is loaded, Shuriken fetches the work from
  OpenAlex (by its `W` id or DOI) and rebuilds the abstract. If that fails, it asks Crossref
  (`api.crossref.org`) for the abstract by DOI. A source that still has no
  text is held as pending with `NO_TEXT`, not counted as off-topic.
- **Missing DOI or identifier.** Shuriken searches OpenAlex (when loaded), then Crossref, by
  title (and year, when known), and accepts a hit only when the titles match.
  An arXiv id, an ACL Anthology id, or an OpenAlex `W` id is enough to verify a
  work on its own.

**What it doesn't do:** a failed lookup never excludes a source and never
spends the model budget. Semantic Scholar isn't a configured source, so it's
never called.

### Zotero: your own library, read-only

If you set `ZOTERO_API_KEY` and `ZOTERO_LIBRARY_ID`, Shuriken can search your
Zotero library through the Zotero Web API.

**What it does:**

- Sends only read requests (HTTP `GET`). Your key goes only in the
  `Zotero-API-Key` header.
- Sends one request per content word of the query, because Zotero would
  otherwise require every word to match, then merges the results. It uses
  Zotero's "everything" search mode, which also matches words in attachment
  full text.
- Reads the item's title, creators, date, publication, DOI, URL, citation key,
  and `abstractNote`. Notes, attachments, and annotations are skipped.
- Treats a tag named `preprint` as a preprint and a tag named `retracted` as a
  retraction.

**What it doesn't do:**

- **It doesn't write to Zotero.** Saving results back is planned
  ([issue #28](https://github.com/erica-janine/krios/issues/28)).
- **It doesn't read your PDFs.** Even when the search matched a word in an
  attachment, the text Shuriken reads is the `abstractNote` field.
- **It doesn't vouch for peer review.** Zotero is your curated library, not a
  peer-review authority. A Zotero item on its own isn't marked peer reviewed,
  so it usually gets the missing-metadata ceiling (T3) and often falls below
  the credibility cutoff. When the same work also comes from OpenAlex,
  OpenAlex's metadata is what earns it a higher tier.

### Duplicates

The same work often turns up more than once: in two queries, from both OpenAlex
and Zotero, or as a preprint and its published version. As each source is
admitted, governance code checks it against every source already in the store
by DOI, work id, arXiv id, published-version DOI, matching title, and
independence group. A match is excluded with `DUPLICATE` (noted, for example,
`same_doi`), so the work counts once. When the published version of a preprint
arrives, the preprint is excluded as `superseded_by_published_version`.

### The AI models

| Role | Model (provider) | What it does | What it can't do |
|---|---|---|---|
| Researcher | `claude-opus-5-5` (Anthropic) | Proposes the plan: scope, key claims, and queries | Approve its own plan or start a search |
| Extractor-Evaluator | `claude-sonnet-5-5` (Anthropic) | Reads each source's text against each claim and returns an excerpt, locator, stance, and proposed tier | Set a grade, a route, or a credibility score. Code checks the excerpt is really in the text and the tier is within the ceiling |
| Critic | `grok-4.7` (xAI) | Scores plans, challenges tiers, writes contradiction briefs that don't rule, and reviews drafts | Use tools, change records, or set a grade. It runs on a different model family on purpose |
| Synthesizer | `claude-opus-5-5` (Anthropic) | Writes the draft from committed evidence | Cite an excluded source or raise a grade. Code checks every citation and grade |

The models and their prices are set per role in `[models.*]` of
`config/policy.toml`. Source text is passed to the models as data, after a scan
for injected instructions (`SUSPECT_CONTENT`). In mock mode, a scripted mock
answers instead and no model is called.

---

## Part 2: The approaches

### A ReAct-style loop

Shuriken follows a reason-and-act loop
([Yao et al., 2023](https://arxiv.org/abs/2210.03629)): plan, act (search),
observe (read), evaluate, update, and then either keep researching, stop and
ask you, or stop and write the report.

### "LLM reasons; code governs"

The models interpret and write. Deterministic code keeps the records, sets tier
ceilings, scores credibility, counts sources, assigns grades, enforces budgets,
and decides when there's enough evidence to stop. If a model proposes something
the rules don't allow, code rejects it and logs why.

### The frozen plan

Before any search, the plan is frozen and given a content hash. Nothing is
searched until you approve it, and any change to the plan needs a new approval
(unless you pre-approved bounded follow-ups with an envelope). The report
records the plan version and hash, so you can see exactly what was approved.

### Tiers and ceilings

Code sets each source's **tier ceiling** from its metadata: peer-reviewed work
can reach T1, preprints and working papers are capped at T2, practitioner
material is T3, and a source with missing metadata gets T3. The
Extractor-Evaluator proposes a tier, the Critic can challenge it, and code
accepts only a tier at or below the ceiling. A source keeps the best tier any
excerpt has earned. See [Reading your report](reading-reports.md) for the tier
table.

### Credibility and the 0.6 cutoff

Each source gets a credibility score from 0 to 1, computed from metadata with
provisional weights: peer review (0.35), an indexed venue (0.25; half that for
a named but unchecked venue), a full publication date (0.20), and independence
(0.20; a quarter of that when the source shares an independence group). A
retracted source scores 0, and a failed venue check can't clear the cutoff. A
source below 0.6 is demoted to corroborative (`BELOW_CUTOFF`): it can support a
claim but never carry it.

### Independence and triangulation: the rule of three

A claim is High only when at least **three independent** T1 or T2 sources
support it, each with credibility of at least 0.6, and the claim isn't
contested. Sources in the same independence group count once. That's what "met
the source-count rule" means. It's a strict, auditable bar, not a measure of
how strong the evidence is.

### Contradictions

When credible sources disagree, the Critic writes a brief with both excerpts.
The brief doesn't rule. You record a decision on a card, and by default the
claim stays contested, so it can't be High. Mechanical conflicts, such as two
records of the same work, are settled by code as duplicates.

### Reason codes

Every exclusion, demotion, or reversal is written to the store with one of
eleven reason codes, who made the change (agent, code, or human), and when.
Nothing is silently dropped, and the report's accounting line shows
`Unaccounted: 0`. The codes are listed in the [Reference](reference.md#the-eleven-reason-codes).

### Cards and human judgment

When the evidence is thin, sources disagree, a draft fails review, or a budget
runs out, Shuriken opens a card and waits for you. Every decision needs a
reason, and that reason goes into the log and the report. See
[When Shuriken stops and asks you](cards.md).

### Budgets and caps

Code checks the limits before every model call: $5.00 of estimated spend and
1,800 seconds of active work per run, a step cap, two follow-up rounds, two
draft revisions, and bounded plan search (9 plans, 25 calls, 180 seconds). A
run that reaches a limit stops at a card with its state saved.

---

## Part 3: Where everything is stored

### Source of truth: KRIOS's own governed record

> **KRIOS's own governed record is the source of truth for what it did.** OpenAlex, Crossref, Zotero, and the AI models are inputs, never the authority. Their records can change, and your Zotero library is yours to edit. What KRIOS saw, graded, and decided lives in the run folder: `events.jsonl` is the append-only history, and `evidence.sqlite` is the current graded snapshot, written alongside the log during the run. Replay checks that a projection of the snapshot and the log still match.
>
> Two limits today: each run has its own record, so there's no memory across runs yet ([#37](https://github.com/erica-janine/krios/issues/37)), and external responses aren't hashed or snapshotted yet ([#36](https://github.com/erica-janine/krios/issues/36)).


KRIOS has no server and no shared database. Everything a run produces lives in
the run folder you name with `--run-dir`. Two of those files are databases or
logs, and the rest are plain JSON or text files.

```text
runs/your-question/          <- the --run-dir folder
├── state.json               the run's working state (JSON)
├── events.jsonl             the run log, one event per line (redacted)
├── evidence.sqlite          the evidence store (SQLite database)
├── llm_calls.jsonl          per-call model log (redacted; summary or full mode)
├── llm_calls/               redacted prompts and responses (full mode only)
├── report.md                the report, once a draft is released
├── report.html              written by `krios report --html`
├── stop-request.json        written by `krios stop`
└── events.pruned.json       written by `krios prune-logs`
```

### The evidence store: `evidence.sqlite`

A single SQLite database file in the run folder, created by `krios run`. It's
the long-term memory for the run, with seven tables:

| Table | What it holds |
|---|---|
| `sources` | Each retrieved work: URL, title, authors, date, venue, publisher, DOI, work id, citation key, peer review, retraction, tier, tier ceiling, credibility, independence group, and status (admitted, corroborative, pending, or excluded) |
| `claims` | Each plan claim: text, grade, and whether it's contested, flagged, or carries a finding |
| `evidence` | Each excerpt: source, claim, verbatim excerpt, locator, stance, and credibility |
| `contradictions` | Pairs of conflicting excerpts and how they were resolved |
| `searches` | Each query run, which source it went to, and how many results came back |
| `decisions` | Every decision, who made it (human or agent), and the rationale |
| `status_changes` | The append-only record of every demotion, exclusion, or reversal, with its reason code |

Status changes are append-only: a reversal is a new row, not an edit. The
store doesn't hold the full retrieved text; that lives in `state.json`.

### `state.json`

The run's working state, rewritten before each model step so a crash can be
recovered. It holds the question, the phase, the frozen plan and its hash, the
cards and their `options`, your decisions and reasons, the cost meter, the
draft, the Critic's reviews, the paths of any `--fixtures` and `--scripts`
files, and the **retrieved text of every source** (the abstracts the
Extractor-Evaluator reads).

### `events.jsonl`

The run log: one JSON line per step, status change, model setting, and
decision. With `[run_log].redact = true` (the shipped setting), every string is
scrubbed before it's written. `krios replay` uses this log to check that a run
can be reproduced.

### `llm_calls.jsonl` and `llm_calls/`

The per-call model log. In `summary` mode (the default), each line records the
agent, model, time, tokens, cost, duration, and outcome. In `full` mode, the
`llm_calls/` folder also holds each redacted prompt and response. `off` writes
neither. `krios calls` reads it.

### `report.md` and `report.html`

The report, built from the store and the saved draft without calling a model.
`report.html` is one self-contained page, with styles, script, and images
inline.

### Fixtures and scripts

Mock runs read `--fixtures` (sources keyed by adapter, `openalex` or `zotero`)
and `--scripts` (scripted model replies) from JSON files you point to, such as
those in `examples/synthetic-recall/`. They're inputs, not outputs, and the run
records only their paths.

### `config/policy.toml`

The versioned rulebook: thresholds, ceilings, budgets, loop caps, retention,
redaction, and models and prices. Agents can't change it. Edit it yourself, or
point `--policy` or `KRIOS_POLICY` at a copy. It holds no secrets, and
`retrieval.openalex_mailto` should stay empty.

### Caches

KRIOS keeps no cache of its own; each run starts fresh in its own folder. The
code includes structure-aware chunking and a sqlite-vec vector index, but both
are built and tested only: question runs don't use them yet, so a run folder
holds no vector index and the `[chunking]` and `[embeddings]` settings don't
change your results. The default embedder downloads nothing. If you opt in to the
`sentence-transformers` embedder, that library downloads its model to its own
cache on your machine. Python's usual `__pycache__` folders are just compiled
code.

### Secrets, personal data, sharing, and deleting

| File | Secrets? | Personal data? | Safe to share? | Safe to delete? |
|---|---|---|---|---|
| `evidence.sqlite` | No keys | Source authors (public). For Zotero items with no URL, the URL includes your Zotero library id | Usually, after checking it for Zotero items you don't want to share | Yes, but you lose the evidence trail; it's kept by `prune-logs` |
| `state.json` | No keys, but **not redacted**: see the note below | Your question, your reasons, local file paths, and retrieved text | **Review before sharing** | Yes, but the run can't continue or be replayed; kept by `prune-logs` |
| `events.jsonl` | Redacted: keys, bearer tokens, and email addresses become `[REDACTED]` | Your question and reasons (email addresses removed) | Generally, after a look | Yes; `prune-logs` removes it after 90 days, and the run can no longer be replayed |
| `llm_calls.jsonl`, `llm_calls/` | Always redacted, even if event redaction is off | Full mode includes prompts with your question and source text | Generally, after a look | Yes; `prune-logs` removes them with `events.jsonl` |
| `report.md`, `report.html` | No | Your decision reasons and source authors | Yes; that's what it's for | Yes; `krios report` (with `--html` for the HTML) rebuilds them from the store |
| Fixtures and scripts | No | Synthetic in the shipped example | Yes | Keep them if you want to replay a mock run, since the run points to their paths |
| `config/policy.toml` | No | No | Yes | No; it's part of the code |

> [!WARNING]
> **`state.json` isn't redacted yet.** The run log and call log scrub keys,
> tokens, and email addresses, but `state.json` is written as is, including the
> retrieved text of every source. Keys are never put there on purpose, but
> anything that came back in a source's text is saved verbatim. Redacting it is
> planned ([issue #21](https://github.com/erica-janine/krios/issues/21)). Until
> then, review `state.json` before you share a run folder.

**Cleaning up.** `krios prune-logs --root runs` removes `events.jsonl`,
`llm_calls.jsonl`, and `llm_calls/` from finished runs older than
`[run_log].retention_days` (90). It keeps `state.json`, `evidence.sqlite`, and
`report.md`, and leaves an `events.pruned.json` tombstone. A run still waiting
on a card is never pruned. Use `--dry-run` first. Deleting a whole run folder
is always safe for KRIOS itself, since no other run depends on it.

**Next:** [Asking a good question](asking-questions.md).
