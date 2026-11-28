# Jackline

**Status: defined.** The Jackline is KRIOS platform governance: the register,
the tiers, and the traceability.

## Definition

A jackline is a line sailors rig along the deck and clip into, so they aren't
swept overboard when conditions get rough.

In KRIOS, the Jackline names the working discipline that keeps AI-assisted
research defensible. Every piece of evidence is traced to its source and graded
by the authority of that source, and every claim records which sources support
it and on what basis.

The Jackline is not a feature. It is the line the researcher clips into: a
fixed, inspectable structure that holds when the work gets fast, heavy, or
delegated to agents. Safety comes from process, not from trusting any one
person or model.

## Role in KRIOS

The Jackline is the governance discipline of the KRIOS platform, built into
software. Shuriken, the evidence-governed multi-agent research system, clips
into it. Each part of the metaphor maps to a mechanism in the platform:

| Jackline element | KRIOS mechanism |
|---|---|
| The register | SQLite evidence store: sources, evidence records, claim-to-source links, decisions |
| The tiers | Source tiering (T1/T2/T3) and claim confidence grades (High / Medium / Low-Med / Low), see [design.md](design.md#source-tiering-and-claim-grading) |
| The traceability | Excerpt and locator on every evidence record; JSONL run log with the actor for every event |
| Clipping in | Deterministic rules the LLM cannot override: tier ceilings, the sufficiency rule, logged status changes |
| Not being swept off the deck | Exclusions and downgrades are never silent; insufficient or contested evidence escalates to the human |

The human stays at the center and directs. Shuriken does the iterative work,
and the Jackline makes sure every claim it hands back can be defended.
