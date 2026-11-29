# KRIOS design

## Purpose

**KRIOS: Governed Research Intelligence** is the platform. It holds the evidence
store, governance (tiering, sufficiency, grading, reason codes, and policy), the
run log, output-style rules, and the LLM wrapper.

**KRIOS Shuriken: An evidence-governed multi-agent research system** is the first
component on the platform. A code controller runs four agents (Researcher,
Extractor-Evaluator, Critic, and Synthesizer). Shuriken helps a researcher
investigate questions across public sources while keeping traceable provenance
from **evidence → claims → conclusions**. The human researcher stays responsible
for consequential interpretation. Shuriken escalates insufficient evidence,
unresolved contradictions, ambiguity, and judgment calls instead of resolving
them itself.

> Make the research process inspectable, not just the answer fluent. The human
> must know, not guess, what machine assistance produced.

## Loop

Shuriken's controller is a ReAct-style loop (Yao et al., 2023, <https://arxiv.org/abs/2210.03629>):

**Goal → Plan → Act → Observe → Evaluate → Update → Continue / Escalate / Stop**

- **Tool results are observations, not evidence.** An observation becomes
  evidence only through an explicit extract-and-evaluate step that writes an
  `EvidenceRecord` (with excerpt, locator, stance, and credibility) to the store.
- **Evaluate** is deterministic: the KRIOS sufficiency rule decides *Stop*; open
  ambiguity or judgment calls trigger *Escalate*; otherwise *Continue*.
- Running out of the step budget without sufficiency also escalates.

Skeleton: `src/krios/shuriken/loop.py`.

## Actions

1. Interpret the question
2. Build a research plan (topics, concepts, claims)
3. Generate queries
4. Retrieve candidate sources
5. Evaluate sources (relevance, credibility, usefulness)
6. Extract evidence
7. Compare / triangulate across independent sources
8. Identify gaps, contradictions, and unsupported claims
9. Run targeted follow-up searches
10. Synthesize with traceable provenance and stated uncertainty; escalate unresolved issues

Enumerated as `krios.shuriken.state.Action`.

## Memory

| Layer | What it holds | Where |
|---|---|---|
| Short-term working state | question, interpretation, plan, recent tool observations, open gaps | `krios.shuriken.state.WorkingState` |
| Long-term structured store | sources and metadata, evidence records, claim-to-source links, contradictions, prior searches, decisions | `krios.evidence_store.EvidenceStore` (SQLite) |

Memory is structured records, **not** conversation history. Working state belongs
to Shuriken. The evidence store belongs to KRIOS.

## Division of labor

| LLM (`krios.llm`) | Deterministic code |
|---|---|
| Interpreting the question | Storing records, IDs, timestamps |
| Planning, query generation | Tracking claim / contradiction status |
| Judging stance on a borderline source | Topical overlap, credibility, tiers, and reason codes |
| Proposing evidence excerpts and stances | Enforcing workflow rules |
| Drafting synthesis | Sufficiency / stop check |

The LLM wrapper, evidence store, sufficiency check, run log, and output-style
rules are KRIOS. Planning, acting, working state, escalation, and tools are
Shuriken. Shuriken calls the platform; the platform does not import Shuriken.

## Sufficiency rule

Configurable via `krios.sufficiency.SufficiencyConfig`.

**Revised (Module 5 checkpoint):** a load-bearing key claim needs

- **≥ 3 independent, credible T1 or T2 supporting sources** (sources sharing an
  `independence_group` count once; credibility ≥ 0.6 placeholder; T3 never counts), and
- **no unresolved contradiction** on that claim.

This is the High grade below. It replaces the earlier two-source rule. A claim with only two sources triggers a targeted
follow-up search (at most two rounds); if that fails it is reported as Medium
with a flag, or escalated. It is never a Stop with a finding.

`SufficiencyConfig.min_independent_sources` defaults to `3`, and
`min_credibility` defaults to `0.6`. Both are read from
[`config/policy.toml`](../config/policy.toml). T3 sources do not count. A
contested claim cannot be High.

With no key claims the run is never considered sufficient.

## Source tiering and claim grading

Every source gets a **tier** (what it is allowed to do) and a **credibility score**
(0-1, computed by code from venue, peer-review status, retraction status, recency,
and independence). Both are required: a T1 source can still fall below the cutoff,
and a high-scoring T3 source still cannot carry a claim.

| Tier | Criteria | Counts toward sufficiency? |
|---|---|---|
| T1 | Peer-reviewed research only | Yes, if credible and independent |
| T2 | Institutional research with disclosed methodology (regulators, standards bodies, official inquiries, major analyst houses); **working papers and preprints without peer review (e.g. arXiv) are capped at T2** | Yes, if credible and independent |
| T3 | Practitioner cases and reporting | No: corroborative only, never load-bearing alone |

**Who tiers:** code sets a tier ceiling from metadata (only peer-review evidence
reaches T1); Shuriken's Extractor-Evaluator proposes the final tier with a rationale where
metadata cannot decide; Shuriken's Critic challenges every load-bearing tier; code accepts
only a tier at or below the ceiling.

The Extractor-Evaluator proposes a tier once per claim it reads a source
against. Code keeps the **best tier any excerpt has earned** (`tier_earned`),
capped by the ceiling: the first proposal replaces the metadata starting
tier, and a lower proposal later is logged as `tier_kept_best` and not
applied. A source's tier describes the source, not how relevant it is to one
claim; relevance is the excerpt's stance. Before this rule the last proposal
won, so a study that earned T2 on the direct claim fell to T3 when it was also
read against a side claim (seen in a golden-set run). A per-claim tier was considered and
not chosen: it needs a tier on every evidence row and a grader change, and
the stance already carries per-claim relevance. The Critic's tier challenge
is still a deliberate re-rating: it replaces the tier and resets
`tier_earned`. A human tier decision also resets it.

**Claim confidence grades**

| Grade | Rule | Use |
|---|---|---|
| High | ≥ 3 independent T1/T2 sources converge, no credible contradiction | Can carry a finding |
| Medium | 2 independent load-bearing sources, or 3 with a bounded contradiction | Shown only with a flag |
| Low | Single source, conceptual, or contested | Shown only with a flag |
| Low-Med | Reaches the Medium count only via forecast or secondary sources | Never relied on for a finding |

**Logged exclusions.** No source is silently deleted. Every status change
(admitted → corroborative, pending, or excluded) is written to the evidence store
and the run log with source, claim, old and new status, reason code, actor, the rule
or excerpt ID, and time. Changes are reversible by a human `Decision` or automatically
when new evidence clears the condition. The final output lists sources considered
and excluded or de-prioritized, with reasons.

Module 6 is the authority for the reason-code list. The closed set has eleven
codes: the Module 5 eight, plus `SUSPECT_CONTENT`, `NO_TEXT`, and `NO_STANCE`.
Four earlier labels still canonicalize so they cannot enter the store as a
twelfth code:
`SUPERSEDED` → `DUPLICATE`, `VENUE_CHECK` → `BELOW_CUTOFF`, and
`LOCATOR_MISMATCH` and `STALE` → `UNVERIFIABLE`.

| Reason code | Trigger | Result |
|---|---|---|
| `RETRACTED` | Retraction flag | Excluded, before tiering |
| `UNVERIFIABLE` | Not attributable, dated, or resolvable; excerpt not at its locator; or, once a currency window is set, a fast-moving source past that window. Before synthesis, also an admitted source with no committed excerpt on the plan's claims (note `no_committed_excerpt`), or one a follow-up round admitted but did not read because the envelope spend cap was reached (`not_extracted_envelope_budget`). A DOI that does not resolve is still verifiable when the record has an arXiv id, an ACL Anthology id, or an OpenAlex id | Pending; not cited. Code auto-reverses when the condition clears, including after a title-and-year lookup fills the gap |
| `DUPLICATE` | Same DOI or work id, same independence group, or an earlier version of a work already held | Merged; counted once. The published version is the one that counts |
| `BELOW_CUTOFF` | Credibility < 0.6, including a failed venue check | Demoted to corroborative |
| `OFF_TOPIC` | Judged irrelevant: the deterministic prefilter, or excerpt ids | Excluded from that claim. A source with no extractable text is `NO_TEXT`, not `OFF_TOPIC`. A neutral-only source is `NO_STANCE`, not `OFF_TOPIC` |
| `NO_STANCE` | Before synthesis, an admitted source whose every committed excerpt on the plan's claims is neutral (note `neutral_on_every_plan_claim`, rule id = the excerpt ids) | Stays admitted with its tier. Not cited, not excluded; listed in the report so the accounting reconciles. Its excerpts stay out of the synthesis packet |
| `NO_TEXT` | Admitted source still has no text after an abstract fetch (OpenAlex `abstract_inverted_index`, then Crossref) | Pending, held for review. Not excluded, and not counted as off-topic |
| `NOT_PUBLIC` | Licensed content | Excluded from public runs and the demo |
| `TIER3_ONLY` | Claim supported only by T3 | Claim graded Low and flagged |
| `RESEARCHER_DECISION` | Human override | As decided (`made_by="human"`) |
| `SUSPECT_CONTENT` | Retrieved text looks like injected instructions, hidden characters, or an encoded payload | Quarantined as pending. The text stays data. The run continues without it |

Sources are regraded whenever new research is added.

## Escalation

`krios.shuriken.escalation` turns open gaps and failed sufficiency checks into
`Escalation` items (insufficient evidence, unresolved contradiction, ambiguity,
judgment call) for the human. Resolutions are recorded as `Decision` rows with
`made_by="human"` or `"agent"`. Escalation reads Shuriken working state and the
KRIOS sufficiency report.

## Run logging

`krios.run_log.RunLog` writes a JSONL activity log **only if a path is given**.
Each entry records the event and its actor (agent, code, tool, or human).
Governance decisions use `code`. The controller also writes a per-call model
log when `[run_log].call_log` is `summary` or `full` (overridable with
`--call-log` on `krios run`, `krios approve-plan`, and `krios decide`).
Summary is `llm_calls.jsonl`, one line per call. Full also stores the
redacted prompt and response. `krios calls` prints it. `krios prune-logs`
deletes it with `events.jsonl`. A Critic draft verdict is a separate
`critic_draft_verdict` event and is recorded even when the call log is off.

## Platform governance

KRIOS platform governance is realized through source tiering, claim grading, and
logged exclusions (above). Shuriken clips into those rules. The
[Jackline](jackline.md) names this discipline and maps each part of it to a
mechanism in the platform.

## P1 governance core

P1 is pure code. It does not call a model or the network. Agents are injected
where a test needs one, and code still makes the decision.

- **Policy.** [`config/policy.toml`](../config/policy.toml) loads into
  `krios.policy.Policy`. Provisional sections are marked in the file: the
  credibility weights, the scholarly-book ceiling, whether High should count
  source types, the currency window, the per-run budget ceiling, and run-log
  retention. Those last three are unset on purpose.
- **Governance.** `krios.governance` assigns tier ceilings, grades
  (High / Medium / Low / Low-Med), and append-only status changes
  (`made_by` is `agent`, `code`, or `human`). The sufficiency gate ignores a
  critic score. A substantive conflict gets one contradiction brief that
  cannot rule; the claim is contested and cannot be High. A logged human
  decision settles the pair and, by default, keeps the claim contested with
  the decision attached (`[loops] decided_contradictions`). Mechanical conflicts (duplicate, superseded version, locator
  mismatch) are resolved in code.
- **Plan search.** `krios.shuriken.plan_search` stops at depth 2, beam 2,
  9 plans, 25 calls, or 3 minutes. The score is 80% code and 20% critic.
  Below 0.40 is pruned. At or above 0.70 can be frozen. The frozen plan is
  held until the human approves it. Follow-up rounds and draft revisions are
  capped at 2 (`krios.shuriken.bounds`).
- **Guardrails.** `krios.guardrails` has the four lanes (`pass_and_log`,
  `flag`, `hold_for_review`, `block_or_stop`) and the untrusted-content scan.
- **Replay.** A run can be repeated with `DeterministicClock` and
  `SequenceIds`. The same inputs produce the same grades, status changes,
  and JSONL events.

```bash
pip install -e '.[dev]'
pytest
```

`pytest` runs the existing store, sufficiency, and output-style tests plus
G01–G24. G18 is the plan-search cap. G19 is the contradiction brief.

## P2 retrieval grounding

P2 adds the pieces the Extractor-Evaluator needs before a question can run
through the controller. P2 itself stops short of that run. P3 runs the
question through the gate and leaves the written synthesis to P4.

- **Retrieval.** `krios.shuriken.retrieval` searches OpenAlex (public REST,
  polite pool) and a Zotero library (Web API v3). The polite-pool address
  is `retrieval.openalex_mailto` in the policy file, overridden by
  `OPENALEX_MAILTO`, overridden by `--openalex-mailto`. An empty policy
  value means unset. The address is not hardcoded, and a real address is not
  committed. `config/openalex.example.toml` shows the placeholder
  `you@example.com`. `ZOTERO_API_KEY` and `ZOTERO_LIBRARY_ID` come from the
  environment. `ZOTERO_LIBRARY_TYPE` is `user` (the default) or `group`.
  A live adapter that fails to load is an `adapter_unavailable`
  event with the reason. The other adapter still loads. A live run with no
  adapter at all stops before planning. Records normalize onto the
  evidence-store source: DOI, title, authors, year or date, venue, type,
  retraction and preprint flags, URL, and a Zotero citekey when the item has
  one. Dedupe uses the P1 identity rules (DOI, work id, arXiv id, normalized
  title, independence group, published version). A normalized title has to be
  at least four words, so a short placeholder does not collapse distinct
  records. Two different subtitles do not match. A short title matches a
  longer one only when the longer one is that title plus a subtitle. arXiv
  is not a separate adapter. An arXiv id on a DOI or a URL is an identity
  key, and a recognized preprint server is an indexed venue.
- **Relevance.** OpenAlex `search` returns an unbounded `relevance_score`.
  That number is not a probability and is not compared to the 0.6 credibility
  cutoff. Code scores the title and abstract against the approved scope by
  counting distinctive words. Generic academic words (`uncertainty`,
  `communication`, `user`, and a year) do not count. A scope with no
  distinctive words, such as `public scholarly sources`, does not filter. A
  work that shares none is stored and logged as `OFF_TOPIC` with rule id
  `relevance_below_cutoff`, and the model is not called.
  Peer-reviewed conference papers (`publishedVersion` on a conference source)
  are venue-indexed and can clear 0.6 at T1. A recognized preprint server is
  venue-indexed and can clear 0.6 at the T2 cap. `venue_indexed = false` is
  reserved for a venue check that failed. The cutoff, the T2 preprint cap, and
  the three-source rule are unchanged.
- **Zotero queries.** The Web API ANDs every word in `q`, and the default
  `qmode` searches only title, creator, and year. A multi-word research query
  therefore returns an empty list. The adapter sends `qmode=everything` (which
  adds attachment full text; it still does not search the abstract field) and
  one request per content term, then merges by item key and ranks by how many
  terms appear in the title, the authors, or the abstract. The key stays in
  the header. A query whose adapter did not load is `retrieve_skipped` and is
  not marked completed, so a later retrieve retries it once the adapter loads.
- **Chunks and vectors.** Admitted source text is chunked (300 to 500 words,
  about 50 of overlap, paragraph breaks preferred) and stored in the same
  SQLite file with sqlite-vec. Embeddings sit behind an embedder interface. The shipped
  default is a deterministic hashing embedder so tests do not download a
  model. A sentence-transformers embedder is pluggable. Chroma implements the
  same interface and raises `NotImplementedError`.
- **Models.** [`config/policy.toml`](../config/policy.toml) names a model per
  agent. Researcher and Synthesizer use Claude Opus (`claude-opus-5-5`).
  Extractor-Evaluator uses Claude Sonnet (`claude-sonnet-5-5`). The Critic
  uses Grok 4.7 (`grok-4.7`) on the xAI Responses API at `https://api.x.ai/v1`.
  Those Anthropic ids were checked on November 16, 2026 against the public
  models overview at <https://platform.claude.com/docs/en/models/overview>,
  where they are the Claude API ids for Opus 5.5 and Sonnet 5.5. The loader
  rejects a Critic family that matches the generators, and it rejects a
  placeholder model id. Clients live in `krios.providers` and read
  `ANTHROPIC_API_KEY` and `XAI_API_KEY` only when `KRIOS_LLM=live`.
- **Extractor-Evaluator.** `krios.shuriken.agents` makes one call per source
  the controller hands it, in parallel up to `extraction.max_concurrency`.
  Before that call, code skips a source with no extractable text, and a source
  whose title and text share no distinctive word with the claim. Each skip is
  logged. Empty text is not off-topic: code first tries to fetch an abstract
  (OpenAlex inverted abstract, then a Crossref abstract). If text is still
  missing, the source is held as `NO_TEXT` rather than excluded as
  `OFF_TOPIC`. A lexical miss is still `OFF_TOPIC` with rule id
  `deterministic_prefilter`. A source that overlaps any claim is still sent
  to the model. The reply must match a schema. Malformed output is logged as
  `extractor_output_rejected` and dropped, not repaired. A provider or
  transport error is `extractor_call_failed` and stays retryable. It does not
  consume the pair. `krios reextract` or `krios resume` calls the model again,
  and the budget meter still applies.
  Proposals go through the governance engine: tier ceiling, locator check,
  `SUSPECT_CONTENT` scan, reason codes, and run-log events. Source text is
  wrapped as data. The model cannot set a grade, a route, or a credibility
  score. The extractor must echo the claim it was given; the comparison folds
  case, whitespace, typographic quotes and dashes, trailing punctuation, and
  UK/US spelling (`-ise`/`-ize`, `-yse`/`-yze`, `-our`/`-or`), and rejects
  any other wording change as `claim_mismatch`.
  Before drafting, code accounts for every admitted source the draft cannot
  cite: a neutral-only source is disclosed as `NO_STANCE` (still admitted), and
  a source with no committed excerpt (every reply rejected) is held as pending
  `UNVERIFIABLE` with `no_committed_excerpt`. A source waiting on a provider
  retry is left for `krios reextract`. One `synthesis_accounting` event
  summarizes both, so a draft cannot fail `unaccounted_sources` on a source
  no revision could cite. A source that supports or contradicts a claim still
  has to be cited.

```bash
pip install -e '.[dev]'
pytest
```

`pytest` sets `KRIOS_NETWORK=disabled` and `KRIOS_LLM=mock`. It does not call
OpenAlex, Zotero, Anthropic, or xAI.

## P3 researcher, critic, and controller

P3 runs one question from plan to a synthesis handoff. It does not write the
synthesis. That is P4.

- **Researcher.** `krios.shuriken.agents` asks Claude Opus for a typed plan:
  sub-questions, key claims, queries per adapter, inclusion and exclusion
  criteria, expected evidence types, and `question_parts` (verbatim spans of
  the question). A payload that does not match the schema is logged and
  dropped. Plans go through the P1 plan search. The accepted plan is frozen,
  hashed, versioned, and held. Any change is a new version with a reason,
  and approval is cleared. When the gate says
  Continue, the Researcher proposes follow-up queries, at most two rounds.
  The approved scope stays. A follow-up that only restates it more narrowly,
  or that names a wider sentence, does not open a new plan version and does
  not replace the scope. A proposal that asks for licensed, confidential, or
  other out-of-scope material is a new plan version and waits again, unless
  a follow-up envelope was granted and the revision is inside it. A new
  source adapter is outside that envelope. A query whose content-token
  overlap with an earlier query for the same adapter is at least 0.8 is not
  sent. The skip is a `retrieve_skipped` event with reason
  `near_duplicate_query`. See
  [Follow-up approval envelope](#follow-up-approval-envelope).
- **Question coverage.** Code splits a question into parts. A question mark
  that is not the only one starts a new part. A coordinating conjunction
  starts a new part when a comma precedes it, or when the next word starts a
  clause (`how`, `what`, `can`, and the same kind of word). `benefits and
  risks` stays one part, because that `and` joins nouns. A single clause is
  not treated as a dropped part: a paraphrase can answer it without repeating
  its words. When there are two or more parts, each part must share a content
  word with at least one sub-question, one query, and one key claim. Words
  shared by every part do not count, so a plan about only the first clause
  does not cover the second. `question_parts` from the model are kept only
  when each one is a span of the question text. If a plan drops a part, code
  asks the Researcher once more and names the missing parts
  (`plan:depth=N:parent=ID:coverage-retry`). If the second plan still drops a
  part, the plan is still frozen and the plan-approval card, `krios status`,
  and the report all show `uncovered_question_parts`. Plan search scales the
  code score by `0.5 + 0.5 * covered / total` before the 80/20 mix, so a
  complete plan outranks a partial one. A partial plan can still be held for
  a person, and the card names the gap.
- **Direct answer.** Coverage maps words; it does not check that any key
  claim answers the question. All four golden-set v1 plans named the
  question's words, yet three of the four plans carried only a side
  branch. `assess_direct_answer` (in `coverage.py`) is deterministic. A key
  claim answers directly when it covers at least 75% of the question's
  concepts (content words; a "long form (ACRONYM)" pair is one concept that
  either form satisfies) and is not framed as a side branch: it does not lead
  with "Secondary", "The effect of", "The benefit of", "Biases in",
  "Mechanism", "Moderators", "When", or similar, and its first clause does not
  turn on "depends on", "is conditional", "is a mechanism", or "is moderated
  by". A label such as "Direct answer:" is ignored, and qualifiers later in
  the sentence are allowed. When no claim passes, the plan-approval card ends
  with a `direct_answer_missing` warning and a `plan_check` event is logged.
  It flags; it does not block, rescore, or rewrite the plan. The fourth plan
  passes this check: its problem was the evidence type it asked for
  (pooled meta-analyses), which this check does not judge.
- **Scope edit.** `krios decide --choice edit --scope "..."` replans when the
  scope text changes by more than whitespace. The task key is `plan:replan`.
  Code freezes the new queries, claims, and sub-questions as the next
  version, hashes that plan, and opens a new plan-approval card. The event
  is `plan_replanned`, with the old hash, the new hash, and the human reason.
  A rejected replan tries the original plan task once (the prompt still
  carries the new scope). If that is rejected too, the previous queries stay,
  `plan_replan_failed` is logged, and the scope text still waits for
  approval. `--edit-mode text` only replaces the scope string.
  `--edit-mode replan` is the default when the scope changes. A follow-up
  envelope does not auto-approve a human edit. The plan stays frozen until a
  person approves it. A follow-up revision is still held to the same-or-narrower
  envelope rules. A human edit is a new approval and is not inside the envelope.
- **Critic.** Grok 4.7, read-only. It scores plans and must cite plan element
  ids. A score with no cited id is discarded and the code score is
  re-normalized. It may lower a tier or flag it. It cannot raise a tier above
  the current tier or the ceiling, and it cannot set a grade or a route.
  Mechanical conflicts are resolved in code. A substantive conflict gets one
  brief that lays out positions and moderators and does not rule. The claim
  stays contested and cannot be High. A logged human decision settles the
  pair so it is not reopened; by default the claim stays contested. Draft
  review is implemented on the Critic. P4 runs it once a draft exists.
- **Controller.** `krios.shuriken.controller` is the state machine: Plan,
  Approve, Retrieve, Extract/Evaluate, Gate, then follow-up, a contradiction
  brief, or hold, then a ready-for-synthesis handoff. It enforces the loop
  caps, the step budget, and the four lanes. The Researcher is told which
  adapters loaded. If the frozen plan names one that did not load, the
  approval card warns. `[retrieval].missing_adapter` is `block` (shipped)
  or `warn`. `block` refuses approval until that source is configured or the
  plan is rejected. `warn` allows approval. A query whose adapter is missing
  is a `retrieve_skipped` event with a reason and is not added to
  `completed_queries`. `krios status` lists it, and the report limitations
  section lists it. A later retrieve retries it once the adapter has loaded,
  and does not log the same skip twice. A run that already wrote a report
  keeps the limitation. Module 6 intervention triggers
  are decision cards. Hold pauses the run. Resume requires a logged human
  decision. A budget or cap exhaustion escalates and does not stop with a
  finding. The per-run cost ceiling stays unset. Every step is a JSONL event.
  The same clock, id sequence, scripts, and fixtures replay the same projection.
  Replay also needs the same adapter-load failures, because those events are
  part of the projection.
- **CLI.** `krios run`, `krios approve-plan`, `krios decide`, `krios resume`,
  `krios reextract`, `krios status`, `krios calls`, and `krios replay` operate
  on a run directory. There is no web UI. `krios resume` reloads a run after a
  crash, catches `state.json` up to the event log and the store (resolved
  cards, and the id counter past every id already used), and continues until
  the next blocking card. `krios decide` on a card that is already resolved
  returns a notice and writes nothing. A contradiction the researcher already
  settled is not briefed again. The Critic brief for a card includes both
  excerpts and the source metadata.

  **Decided contradictions.** `[loops] decided_contradictions` (default
  `keep_contested`) decides what `record_decision` on a `genuine_contradiction`
  card does to the claim. Every open pair on the claim is marked resolved, so
  the settled-contradiction rules below apply and the same pair never reopens
  a card. Under `keep_contested` the claim also stays contested: a
  claim-level `RESEARCHER_DECISION` status change from `contested` to
  `contested` is logged, the grade stays below High (Medium with two or more
  independent supports, otherwise Low), the reason reads
  `contested, decision recorded`, and the report shows
  `Contested: yes, decision recorded` with the decision. A decided contest does
  not hold the run. When the claim already has `min_independent_sources`
  independent supports, no follow-up round is spent on it, because only the
  contest keeps it below High. `clear` restores the earlier behavior: the
  decision clears the contest and the claim can then be High.

  **Settled contradictions.** `[loops] settled_contradictions` (default
  `qualify`) decides what a new contradiction does on a claim that already
  has a recorded researcher decision. A new pair is *materially new* when
  (a) its contradicting source outranks, by tier, every contradicting source
  that decision covered, or (b) the claim's unsettled contradicting T1/T2
  independence groups reach `min_independent_sources`, so the weight of
  evidence could flip. A pair that is not materially new is attached as a
  qualifier under the earlier decision: one resolved contradiction row per
  contradicting source, with the decision quoted, a
  `contradiction_qualified` event, no Critic brief, and no card. The report
  shows the claim as contested with that decision. Materially new pairs are
  batched into one blocking card per claim (one brief on the first pair, the
  rest listed), and one decision resolves them all. `card` restores the
  earlier behavior, one blocking card per new pair. One golden-set run raised three
  rounds of cards on claims the researcher had already decided.

```bash
krios run --question "..." --run-dir runs/example --fixtures corpus.json --scripts scripts.json
krios status --run-dir runs/example
krios approve-plan --run-dir runs/example --reason "Scope is right"
krios decide --run-dir runs/example --card CARD --choice record_decision --reason "..."
krios resume --run-dir runs/example
krios reextract --run-dir runs/example
krios replay --run-dir runs/example
```

## Follow-up approval envelope

The first live run treated every insufficient-evidence follow-up as a new
plan version (v2, then v3). Each version cleared approval and waited, even
when the researcher had already accepted the question, the source adapters,
and a bound on how far the run could go. Re-approving those revisions was
the tedious part. The policy cap is still `max_follow_up_rounds = 2`.

**Rationale.** The human stays at the gate that chooses the question and the
bounds. Code may apply that grant to a later revision. The model proposes
queries. It does not approve them, and it does not decide that a revision is
inside the grant. That split is the same rule as the rest of Shuriken: the
LLM reasons, and code governs. The default does not change. With no grant,
every revised plan waits, as it did before.

**How a grant is made.** Two switches, either of which is enough:

- CLI, for one approval: `krios approve-plan --allow-follow-ups N --follow-up-budget X`.
  The same flags work on `krios decide --choice approve`. `N` of 0 opts out.
- Policy, for every approval, in `[loops]`: `follow_up_envelope = true` plus
  `follow_up_envelope_rounds` and `follow_up_envelope_budget_usd`. The shipped
  file leaves this off (`false`, 0 rounds, $0). A positive
  `follow_up_envelope_rounds` while the switch is off does not grant anything;
  it only tightens the largest `N` the CLI may pass. A positive
  `follow_up_envelope_budget_usd` tightens the largest budget the same way.

The resolved `N` and budget are stored on the approval action. Replay uses
those numbers. A later edit to the policy file does not change a run that
was already approved. A run recorded before this existed has no envelope
fields, and replay treats that as no grant.

**Guardrails.** All of them are code. A follow-up plan revision is
auto-approved only when every one holds. The first failure wins, and the
card names it.

| Guardrail | Inside the envelope | Still waits |
|---|---|---|
| Rounds | Auto-approved revisions so far are below `N`, and `N` is at most `max_follow_up_rounds` (2 in the shipped file). A policy rounds value above 0 tightens this further. | The next revision. |
| Spend | Estimated model spend inside follow-up rounds is under the budget. Spend before the first round (extraction of the approved plan) and after the rounds (synthesis, draft review) does not count. The budget cannot exceed `per_run_cost_ceiling_usd` when that ceiling is set ($5.00 shipped). While a round runs, the meter refuses any model call once the round would pass what is left of the budget; the round stops there (`envelope_boundary_stop`), replies it already paid for are kept with their evidence (`budget_halt_kept_results`), sources it admitted but did not read are held as pending `UNVERIFIABLE` (`not_extracted_envelope_budget`), and the run holds on the spend card. Calls already in flight finish, so the overshoot is at most one batch of `extraction.max_concurrency` calls. | The revision, or an in-scope round that would search past the cap. |
| Scope | The revised scope is the approved scope, or a narrowing of it. A narrowing keeps the approved wording and adds only years, a small set of constraint words, or words already in the original question. | A paraphrase, a dropped word, or any other added word. Code will not guess that two sentences are the same question. |
| Sources | No query, and not the scope text, asks for personal, licensed, or confidential material. A closed widening list (news, blogs, Wikipedia, social media, the open web, and similar) is refused unless the original question already used those words. | Anything the out-of-scope check or that list matches. |
| Adapters | Every query adapter is one of the adapters on the plan at the moment of the grant. | A new source adapter. |

An edit of the plan is not a follow-up. It always waits. A human `widen` is a
follow-up revision: it is auto-approved only when the scope they pass is
inside the same guardrails. Otherwise it waits for `approve-plan`, as before.

A follow-up proposal does not replace the approved scope. A narrower
restatement, and a wider sentence that is not itself non-public, both leave
the approved scope in place and do not open a new plan version. The
same-or-narrower check applies when a revision does change the plan: a human
widen, a proposal that asks for non-public material, or a query adapter the
envelope does not include. The narrower wording is not stored. A wider
wording is stored only so a person can see it, and it is not auto-approved.
The report lists each auto-approval, and a stop note when the run was stopped,
under the approved plan and under Decisions.

Code hashes the new plan (approval does not change the hash; the revision
does) and logs `plan_approved` with actor `code`, approver `human` (the
person who granted the envelope), and reason `approved under envelope <hash>`.
The hash is of the grant: rounds, budget, scope, question, adapters,
approver, the approval reason, and the plan hash at grant time. Rounds used
and spend are counters. They are not part of the hash. `krios status` prints
the envelope, the spend, the rounds, and each auto-approval. It does not
advance the run.

**Stop.** `krios stop --run-dir DIR --reason "..."` ends a run that has not
written a report. No finding is written. A later approve or decide is
refused. The command also writes `stop-request.json`. A command already
inside follow-up, retrieval, or drafting reads that file and stops before
the next auto-approval, the next search, or the next draft revision.
`krios stop` while the run is paused is the replayable stop: it is an action
in the run log, and replay runs it in order. A stop file that lands in the
middle of a command is honored then, but replay runs each recorded command
to completion before the next action, so that interrupt can replay
differently. That gap is called out under open questions.

```bash
krios approve-plan --run-dir runs/example --reason "Scope is right" \
  --allow-follow-ups 2 --follow-up-budget 1.50
krios status --run-dir runs/example
krios stop --run-dir runs/example --reason "Stop this follow-up"
```

**Open questions for the researcher.**

- Should a paraphrase of the approved scope ever count as inside, or is
  "keep the approved wording" the rule to keep? Code cannot tell that two
  different sentences are the same question, so a paraphrase waits.
- `N` counts auto-approved plan revisions, not in-scope follow-up rounds that
  do not change the plan. Those rounds still stop at `max_follow_up_rounds`
  and at the spend cap. Should `N` also count them?
- The widening list is closed. Is news, blogs, Wikipedia, social media, and
  the open web the right list, or should any added word that is not in the
  question wait, with no separate list?
- A stop file during a running command is not replayed at the same moment as
  it was noticed. Is `krios stop` between commands enough, or does a
  mid-command stop need to be replayable too?

## P4 synthesis and the report

P4 starts from the ready-for-synthesis handoff. It writes the draft and the
report. It does not add a new retrieval adapter.

- **Synthesizer.** `krios.shuriken.agents` asks Claude Opus for one typed
  draft. The model has no tools and cannot write the store. Every claim
  sentence cites committed evidence ids and locators. UK English is in the
  prompt and is checked in code. Quoted excerpts and titles stay verbatim.
- **Output checkpoint.** Code rejects a draft that cites an uncommitted,
  excluded, or unknown record, or that shows a higher grade, a hidden
  contested flag, or a finding on a claim the store does not mark as one.
  Medium, Low, Low-Med, and contested claims have to be hedged. T3-only and
  Low-Med material cannot carry a finding. A contested claim is shown with
  both positions and the logged human decision when one exists. American
  spellings outside quotes are flagged and the draft is not released. The
  four lanes apply: pass and log, flag, hold for review, and block or stop.
  Hold for review is a decision card.
- **Critic.** Draft review stays read-only. A review that does not cite a
  claim id or an evidence record id is discarded. The Critic cannot set a
  grade or a route. Each review is a `critic_draft_verdict` event with the
  verdict, the note (reasons), and the issues list. That event is written
  whether or not the per-call log is on. A `draft_review_failed` card stores
  the same reviews, `krios status` prints them, and `state.json` keeps
  `critic_reviews` for the report.
- **Revision cap.** The original draft plus at most two revisions. The next
  failure opens a `draft_review_failed` card (`human_edit`, `accept_flagged`,
  `rerun`, `end`) instead of looping. `human_edit` takes a replacement draft
  from the researcher (`--draft-file` or `--draft-text`, JSON in the draft
  schema), runs it through `assess_draft`, and releases it labeled
  human-edited and flagged; a draft that fails leaves the card open.
  `accept_flagged` releases the last draft that passed the code checks, marks
  the Critic review as waived, and does not treat the run as carrying a
  finding. `rerun` starts another capped cycle. `end` stops without a finding;
  older cards call it `edit`.
- **Report.** `krios.shuriken.report` writes Markdown in the run directory.
  The draft checks (`assess_draft`, `reconcile`) are unchanged. The reader-facing
  text is built in `report_view` from the store, and `report_html` writes HTML
  from that same view. It does not convert Markdown. A docx renderer is not
  part of this phase. Sections, in order:
  - question, approved plan version and hash, and the Critic review line
  - a short key for source tiers (T1, T2, T3) and claim grades (High, Medium,
    Low, Low-Med), the policy schema version the run was graded under, and
    pointers to the full definitions in `docs/design.md` and `docs/runbook.md`
  - findings and flagged claims. A claim heading is the governed claim text.
    The internal claim id is a label under it. Each citation names the evidence
    id, tier, and locator, then a short author, year, and title, a DOI link
    when the stored DOI resolves as a DOI, and a second link when the work URL
    is not a `doi.org` URL. When the researcher releases a draft with
    `accept_flagged`, Findings lists those claims and labels them as flagged.
    It does not say `None.` Passing release criteria still requires a Critic acceptance,
    grade High, and `carries_finding`. A Low claim in a Critic-accepted draft
    stays under Flagged claims.
  - contested claims, with both positions and the logged decision
  - every human decision note from the store
  - limitations
  - every non-cited source, with its reason code and a DOI or URL
  - the reconciliation counts
  - a reproducibility footer (LLM mode, models, policy schema version, run id).
    A mock run lists the configured model ids and says that no model was called.
  - references: each cited source once, with authors, year, title, venue, tier,
    DOI, URL, and the evidence ids that cite it
  Critic decline lines come from `critic_reviews` (verdict, note, and issues).
  Older optional keys (`critic_reasons`, `critic_review`, `draft_review`,
  `last_draft_review`) are read only when that list has no decline lines. If
  the Critic did not accept the draft and no reasons were stored, the report
  says they were not recorded. Searches that did not run (`skipped_queries`,
  including an adapter that failed to load and a near-duplicate query) are
  limitations, not completed searches. An off-topic exclusion stays in the
  excluded list with `OFF_TOPIC` and a DOI or URL. Each non-cited source shows
  its reason code with the note from its latest status change, for example
  `DUPLICATE (superseded_by_published_version:dup-a)` or
  `NO_STANCE (neutral_on_every_plan_claim)`.
  Counts reconcile with the store. `krios report --run-dir DIR` prints the
  Markdown and rewrites `report.md`. It does not call a model. `krios report
  --run-dir DIR --html` also writes `report.html`: one file, inline CSS and
  script, no external fetch. Source text is escaped. The page has the question,
  a status badge, date, spend, and active duration when the run recorded them,
  a summary with grade chips and source counts, a sticky table of contents,
  citation cards, a sortable and filterable reference table, collapsible plan,
  limitations, excluded-source, and reproducibility sections, a searchable
  excluded list, print rules, a narrow-screen layout, and `prefers-color-scheme`
  for light and dark. `krios run` still stops for plan approval.
  `krios approve-plan` and `krios decide` continue into synthesis when the
  gate is ready and a draft is available.

```bash
krios run --question "..." --run-dir runs/example \
  --fixtures examples/synthetic-recall/fixtures.json \
  --scripts examples/synthetic-recall/scripts.json
krios approve-plan --run-dir runs/example --reason "Scope is right"
krios report --run-dir runs/example
krios report --run-dir runs/example --html
```

## Language convention

- **Documentation** (this file, the README, code comments, checkpoint outlines): American English.
- **Shuriken output** (research plans, syntheses, escalation messages shown to the researcher): UK English, because it feeds UK-standard academic work.
- `krios.output_style.OutputStyle` holds the locale (`en-GB` by default) and the system instruction for the LLM. `find_us_spellings` deterministically flags common American spellings in generated text for correction or review.
- Quoted evidence, source titles, and proper names are never respelled; provenance requires them verbatim.
