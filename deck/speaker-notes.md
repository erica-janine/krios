# KRIOS overview: spoken script

Speaker notes for the KRIOS overview deck at erica-janine.github.io/krios. Bracketed lines are stage cues.

## Slide 1: KRIOS: Governed Research Intelligence

1. What if an AI research assistant had to show its work, and had to stop when the evidence wasn't enough?
2. My name is Erica Henson, and I'm the author of KRIOS, the Knowledge and Research Intelligence Orchestration System. It's an evidence-governed multi-agent research assistant, currently at release v1.2.0.
3. You can find the public repo at github.com/erica-janine/krios. The code, the README and the docs are all there under the Apache 2.0 license. This presentation is the public page published from that same repo, at erica-janine.github.io/krios. It's online along with these speaker notes, so you can go back through it later for more detail.

## Slide 2: Two names, one system

1. KRIOS is the platform. It holds the evidence store, the governance rules for tiering, sufficiency, grading, reason codes and policy, plus the run log, the output-style rules and the LLM wrapper.
2. Shuriken is the first system built on KRIOS. It has four agents, the Researcher, the Extractor-Evaluator, the Critic and the Synthesizer, all working under one code controller as a single system.
3. Shuriken's job is to help a researcher investigate a question across public sources, with a traceable path from the evidence to the claims to the conclusions. And yes, the names are a nod to Mass Effect.

## Slide 3: Fluent answers are not evidence

1. KRIOS is for a researcher who investigates a question across public sources and stays responsible for the conclusions. It doesn't replace reading the sources. It narrows the field, cuts the time spent vetting search hits and turns up more relevant known sources than a simple search would.
2. Here's the problem. LLMs write confident prose whether or not the sources support it, and overclaiming is hard to spot from the text alone. When a person approves an output they can't inspect, that approval is a weak control.
3. So the fix is a process, not a better prompt. I made the research process inspectable so the researcher knows, rather than guesses, what the machine produced. The principle behind it is simple: observations are not evidence.

## Slide 4: One claim, from draft to decision

1. Here's one real claim from golden-set run E1, which asked whether automation bias reduces how often people override AI recommendations. I'll walk it in four steps: the draft, the supporting excerpt, the Critic's objection and the human decision. [Review each of the 4 cards.] Note that the Critic's objection was "The draft should not be accepted."
2. The excerpt was real. It's from Di Zeng et al., 2026, tier T2, with evidence ID 0318. The Critic still declined the draft three times, and it objected to the wording, not to missing evidence.
3. As the researcher, I accepted the draft flagged and wrote the report. That claim did not pass release criteria. This is the problem the rest of the deck explains. Fluent prose can outrun what the sources support, and a person has to make the call.

## Slide 5: The LLM reasons, but code governs

1. This is the core idea of the design. The LLM interprets, plans, proposes excerpts and stances, and drafts. Deterministic code stores the records, computes the tiers, enforces the workflow rules and decides when the evidence is sufficient. The sufficiency gate ignores any Critic score, so no model can talk its way past it.
2. The goal is to answer a research question with every claim tied to an excerpt that can be checked. Success means no grade higher than the evidence allows, nothing dropped silently, judgment calls going to a person, and every run staying within budget. These are the criteria I test against in the evaluation later on.
3. I set clear boundaries. KRIOS uses public sources only, through OpenAlex and a read-only Zotero library. A future release will let the researcher set up their own sources. A human approves the plan, and each run is capped at $5 and 30 minutes. Tool results count only as observations until an explicit extraction step adds an excerpt, a locator, a stance and a credibility rating.

## Slide 6: The Jackline

1. A jackline is the line sailors clip into so they aren't swept overboard. In KRIOS, the Jackline is the governance discipline Shuriken clips into: the register, the tiers and the traceability.
2. Clipping in means following deterministic rules the LLM can't override. Staying on deck means nothing is excluded silently, and weak or contested evidence goes to the human.
3. Shuriken is the first system to clip into the Jackline. The rules live in code and policy, so they can be tightened or extended without changing the agents.

## Slide 7: Four agents, one controller, two public sources

1. Here's who does what. The Researcher and the Synthesizer run on Claude Opus, and the Extractor-Evaluator runs on Claude Sonnet. The Critic runs on Grok, a different vendor, so it isn't checking its own model family's work. In short, agents propose and code disposes.
2. Once the plan is approved, the Shuriken loop runs on its own. It's based on ReAct, which interleaves reasoning with action (Yao et al., 2023): goal, plan, act, observe, evaluate and update. Then it either continues, escalates to the researcher, or stops and synthesizes with provenance and uncertainty. Its memory is a structured SQLite store of sources, evidence, claim links, contradictions, searches and decisions, not chat history. I planned LangChain for the agent calls and the control loop, and dropped it because the design didn't need it. The loop is the thing being governed, so it's plain Python code that can be read and tested, and the agents call the models through one wrapper with typed outputs. That also means fewer moving parts, so there's less to secure.
3. The guardrails are built in. The Critic is read-only, and any review that cites no claim or evidence ID is discarded. Zotero is search and fetch only. Retrieved text is treated as data, and text that looks like instructions to the model quarantines the source. Every check lands in one of four lanes: pass and log, flag, hold for review, or block or stop.

## Slide 8: Freeze the plan, then collect evidence with receipts

1. The Researcher starts by proposing a plan: the sub-questions, key claims, queries, and inclusion and exclusion criteria. There's more than one good way to break down a question, so instead of taking its first idea, it runs a small tree search. Each candidate plan can branch into refined versions of itself. Depth is how many rounds of refinement it gets, and beam is how many of the best candidates it keeps at each round. The rest are dropped. I set depth to 2 and beam to 2, with hard caps of 9 plans, 25 calls and 3 minutes. An earlier version of the design went three levels deep with up to 15 plans. I cut it back because the extra rounds cost time and budget without adding much to the plan, and I wanted every run to stay under a $5 and 30-minute cap.
2. The plan is then frozen, hashed and versioned, and a human has to approve it before anything is searched. Code checks that every part of the question is covered by a sub-question, a query and a key claim.
3. Every piece of evidence is an excerpt with a locator, and every synthesized sentence cites evidence IDs, so a reader can open the DOI and find the exact sentence. Every run records its plan's hash in the run log and the report, so you can verify which plan it ran under. Looking up a plan by its hash comes in a future release with the cross-run store, which is tracked as open issue 37 in the repo.

## Slide 9: Sources earn trust and claims earn grades

1. There are three source tiers. T1 is peer-reviewed work. T2 is institutional research with a disclosed method, and preprints are capped at T2. T3 is practitioner material, and it can only corroborate. Code sets a tier ceiling from the metadata, and the Extractor-Evaluator proposes a tier at or below it. The Critic challenges the tiers that carry the most weight, and code records the result.
2. Grades are computed by code, not asserted by a model. A High grade needs at least three independent, credible T1 or T2 sources and no credible contradiction. Medium and Low are always flagged. High means the source-count rule was met, not that the prose is right.
3. Eleven reason codes, such as RETRACTED, DUPLICATE and TIER3_ONLY, explain every exclusion or demotion. Nothing is dropped silently.

## Slide 10: When evidence runs thin, the run stops and asks

1. This is where human-led becomes concrete. When the evidence is insufficient, sources genuinely contradict, or a draft fails review, the run stops and puts a blocking decision card in front of the researcher. The choices include accepting it flagged, widening the search and rerunning. Added in v1.2, there's now a human edit, which goes through the same code checks and is labeled as human-edited.
2. The release flow goes draft, code checks, then the Critic, with at most two revisions. A run passes release criteria only when the Critic accepts, the grade is High and the claim is eligible. Otherwise it's released flagged or not at all. The live-006 header here is a real flagged release. Clicking it opens the actual report this run generated, with all the detail in it. It's one example of the output KRIOS produces. Today each run keeps its own report and records. Saving them to a store you can search across runs is on the roadmap as issue 37.
3. Reliability is built in too. Each run has a $5.00 cost ceiling and 1,800 seconds of active work, checked before every model call and configurable in config/policy.toml. A run that hits a cap or a provider error stops with its state saved. `krios resume` picks it back up without deciding any card for you, and the logs are redacted as they're written.

## Slide 11: How it’s built

1. It's plain Python 3.11 or later, with one command-line tool and no agent framework. The main commands are `krios run`, `approve-plan`, `decide`, `status` and `resume`. Pydantic models define the JSON each agent must return, and code checks every reply before it's used.
2. There are two model APIs. Anthropic Messages runs Claude Opus and Sonnet, and xAI Responses runs Grok 4.7. There are also three source APIs, each with its own job. OpenAlex is a free, open catalog of scholarly works, so it gives broad public coverage with the metadata code needs to set tiers. Crossref is the registry behind DOIs, and KRIOS falls back to it after OpenAlex to look up a work by title and year or to fetch an abstract. Zotero is my own research library, one I'm currently evaluating. I come across research and journal articles all the time, so it makes sense for that library to be part of every run. The sources I've already curated come in alongside the search, which keeps me, the human, clearly in the loop. KRIOS only searches and fetches from it and doesn't write to it. Writing admitted sources back to the library, with human approval, is being evaluated for a future release as open issue 28 in the repo. KRIOS's own governed record is the source of truth for what a run did. The outside services are inputs, never the authority.
3. Each run has its own SQLite evidence store, kept beside an append-only event log. The rules live in config/policy.toml, and pytest runs in GitHub Actions on every push. An offline mock mode runs the full flow for free, so a reviewer can try it straight from the README.

## Slide 12: Two live runs, none passed release criteria

1. Here's KRIOS on a real question. Both live runs asked the same one: "What are the main risks of relying on large language models, and how can their outputs be evaluated?" They used public literature from OpenAlex and my Zotero library. Live-004 cost $1.81 and took about 19 minutes. Its calibration claim was graded Low and flagged, and the Critic didn't accept the draft.
2. In live-006, the Critic declined the draft three times. It cited unanchored figures, an unsupported superlative and single studies stretched too far. Of 87 sources retrieved, 59 were cited and 28 were excluded or de-prioritized, and none went unaccounted for. That run cost $2.24 and took about 15 minutes.
3. I released both runs flagged, and neither passed release criteria. That's governance doing its job on real output. The Critic caught the overclaiming, and the record shows why. I'll cover live-006's High grades on the upcoming Limitations slide.

## Slide 13: A golden set with traps and pre-written expectations

1. Here's how I tested it. I created a fixed collection of test cases where the right outcome is decided ahead of time — a golden set — so the system's results can be checked against it. Mine mixes live and synthetic runs. A live run searches the real public literature. A synthetic run uses a small set of sources I built for the test, so I know exactly what's in it, like a retracted paper or a duplicate. The models still run for real, and the costs are real too. I wrote down the expected outcome for each case before I ran the live tests, and I never edited those expectations afterward. Each check is marked pass, fail, partial or not applicable.
2. The cases are built to test the controls. There's a retracted source, duplicates, thin literature, a contradiction, a practitioner-only claim and a calibration check with a known answer. Across every run, I also checked that it stopped at plan approval, the citations resolved and nothing went over the $5 cap. I also checked that the agent output was in UK English. That's configurable, and I set it that way because my research was and will be at a British university.
3. I'll be plain about the misses. The traps worked, but the High-grade expectation failed in the retracted-source rerun and was only partial in the duplicate trap. Two runs, E1 and the calibration check, cost more than I predicted. In total that's 10 runs for $11.56, none over the cap, and only E4 passed release criteria.

## Slide 14: Grades follow the evidence, and the evidence is thin

1. Here are the results. The point isn't that KRIOS found answers. It's that it graded honestly and said so. [Walk the grades on chart 1.] Only E4, the preprint-heavy topic, passed release criteria, and its High grade rests on four T2 sources that were abstract-only. Every other run was released flagged or ended without a report.
2. The traps worked. The retracted source was excluded before tiering, and its implausible effect size of 2.1 never showed up in either run. Duplicates were merged, and the published copies were the ones cited. The practitioner-only run ended with no report, and KRIOS didn't make one up.
3. [Press Next for chart 2.] This chart shows the evidence kept by tier, and it leans heavily on T3. No golden-set run kept a T1 source. So KRIOS leans toward releasing less, and flagging it, rather than overclaiming. I'll cover the limits of that evidence on the Limitations slide.

## Slide 15: Bounded cost, nothing unaccounted

1. Cost is a governed control, not an afterthought. Every run, golden and live, stayed under the $5 cap. The cap is set in policy, in the config file and not in code, and $5 was the value I chose for these first runs. The whole golden set cost $11.56 across all 10 runs. On the chart, the shaded bands are the cost ranges I predicted ahead of time, and the dotted line is the cap.
2. Two runs went over my predictions. Automation bias came in at $4.80 against a range of $1.50 to $3.00, and the calibration check came in at $2.67 against $1.00 to $2.50. The preprint-heavy topic came in under, at $0.89. Both overruns still stayed under the cap, and I show them rather than hide them.
3. The accounting reconciles. Every source a run retrieves ends up cited, excluded or de-prioritized, and none goes unaccounted for. Automation bias, for example, retrieved 163 sources, cited 32 and excluded or de-prioritized the other 131. That ties back to the rule I set at the start: nothing is dropped silently.

## Slide 16: The tests found real bugs. The fixes shipped in v1.2.0.

1. Testing the governance with traps and pre-written expectations did what it was supposed to do. It found real bugs in my own system. There were four: a tier overwrite, silent source drops, repeated contradiction cards and a budget overshoot.
2. [Walk each row as bug, fix, evidence.] A later excerpt could overwrite a better stored tier, so now KRIOS keeps the best tier, and the duplicate trap rerun's claim rose from Low to Medium as a result. Some admitted sources were neither cited nor listed, so now every source is accounted for, and the automation bias report covers all 163. Settled contradictions kept reopening until the budget ran out, so now they attach to the claim as qualifiers. And one follow-up spent $2.51 against a $1.50 budget, so now there's a hard stop at that limit.
3. All of these fixes shipped in v1.2.0, along with the human edit path I mentioned earlier. One caveat: the retracted-source rerun didn't exercise the tier fix, because its claim only ever had T3 proposals. So that fix is confirmed by the duplicate trap, not by every run.

## Slide 17: What these results do and don’t show

1. Here's what the results do show. Only E4 passed release criteria, and everything else was flagged or, for the practitioner-only run, not released at all, which is what the design is supposed to do. Every run stayed under the $5 cap, the traps worked and the source accounting reconciled with nothing unaccounted for.
2. Here's what they don't show. The evidence is abstract-level and mostly T3 or preprints, and the golden set didn't keep a single T1 source. These are one researcher's runs on public and synthetic material, not a broad benchmark. The 1,800-second time cap can fire in the middle of synthesis, and the automation bias run needed a resume because of it. Some policy settings, like the credibility weights, are still provisional. When sources contradict, KRIOS hands it to the researcher but doesn't yet search to resolve it. And the seeded attack cases I planned for security testing aren't built yet.
3. As promised, here's live-006 in one place. Its High grades met the source-count rule, but the Critic declined the draft, so they didn't pass release criteria. Read them as a count-rule result, not proof the prose is right. The evidence is abstract-level, and most of the T2 sources behind those claims are preprints. The run also came before the keep-best-tier fix, so 36 sources were wrongly downgraded from T2 to T3, which is why the report looks so T3-heavy. Each of these limits points to something on the roadmap, which is next.

## Slide 18: Conclusion: governed by code, with a roadmap to harden it

1. So here's the conclusion. KRIOS shows that an LLM research assistant can be governed by code. It releases less, flags what it can't prove and keeps a human at every decision. [Click to reveal roadmap.]
2. [Open "See how KRIOS evolved."] Here's how the design got here. It started as one research agent and became a feedback loop with structured memory, not one long prompt. Across six stages, the system got smaller and the evidence bar went up. The Planner merged into the Researcher, a High grade went from needing two sources to three and plan search shrank to depth 2 and 9 plans. I first picked CrewAI to keep the Planner and the Critic as separate agents, then cut it when plain code could do the same job with less abstraction. LangChain went the same way, and the stack became plain Python. Versions 1.0 and 1.1 were the baseline releases, and v1.2.0 brought the governance fixes from slide 16.
3. The roadmap answers the limits on the last slide. A MAESTRO threat mapping across all seven layers is drafted against v1.2.0. It covers 64 threats: 30 Implemented, 28 Partial and 6 Gap. MAESTRO is the Cloud Security Alliance's threat-modeling framework for agentic AI, and its findings will drive the hardening work: plan integrity checks, tamper-evident run records, better budget and failure handling and broader prompt-injection testing. After that comes a bigger evaluation set with comparison runs, plus features like a contradiction-resolution search, Zotero write-back with human approval, plan lookup by hash and a runbook site.

## Slide 19: Further exploring

1. Everything I've shown today is in the public repo at github.com/erica-janine/krios. Start with the README. It covers what KRIOS and Shuriken are, how to set it up and what it costs to run, and it's where you'll find the runbook as it comes together. Then the docs folder has the design notes and the testing notes, so you can see how the governance works and how I tested it.
2. You don't need to spend anything to try it. Live runs need funded Anthropic and xAI API accounts, but the offline mock mode runs the full flow for free. The Releases page has the notes for each version, and the Roadmap card opens the milestones, with every open item listed on the issues page.
3. The design evolution and the full reference list are linked here too, along with MAESTRO, OpenAlex, Crossref and Zotero. Thank you for your time. If you have any questions or want to discuss KRIOS and Shuriken, I'm happy to connect on LinkedIn.
