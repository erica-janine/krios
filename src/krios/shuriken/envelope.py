"""Follow-up approval envelope.

The human researcher may grant one when approving a frozen plan. Code then
auto-approves a later follow-up plan revision only when every guardrail below
holds. The model cannot grant an envelope, and it cannot widen one.

Guardrails, all of them code:

- **Rounds.** At most N auto-approved revisions, and N cannot exceed
  ``max_follow_up_rounds``.
- **Spend.** Estimated model spend inside follow-up rounds stays under the
  budget named at the grant. Spend before the first round (the original
  plan's extraction) and after the rounds (synthesis, draft review) does not
  count. The budget meter enforces the cap inside a round, at each call.
- **Scope.** The revised scope is the approved scope, or a narrowing of it.
  A narrowing keeps the approved wording and adds only years, constraint
  words, or words already in the original question. Any other wording is
  treated as widening and waits. Code does not judge paraphrases.
- **Sources.** No query may ask for personal, licensed, or confidential
  material. A closed list of widening terms (news, blogs, the open web, and
  similar) is refused unless the original question already used those words.
- **Adapters.** Every query adapter is one of the adapters on the plan that
  was approved when the envelope was granted. A new source adapter waits.

The default is no envelope. A missing grant, or an explicit zero, leaves
every revision waiting for a person, which is the previous behavior.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from krios.governance.errors import GovernanceError
from krios.policy import Policy
from krios.shuriken.decisions import text_out_of_scope

# Logged exactly, with the envelope hash appended. Status prints the same phrase.
APPROVED_UNDER_ENVELOPE = "approved under envelope"

# Researcher-facing. UK spelling: these strings are shown on decision cards.
_OUTSIDE = "No search runs until you approve it."
DETAIL_ROUNDS = (
    "The follow-up envelope has no rounds left, so the plan needs approval again. " + _OUTSIDE
)
DETAIL_BUDGET = (
    "The follow-up spend cap is reached, so the plan needs approval again. " + _OUTSIDE
)
DETAIL_SCOPE = (
    "The revised scope widens past the approved question, so the plan needs approval again. "
    + _OUTSIDE
)
DETAIL_ADAPTER = (
    "The follow-up names a source adapter the approved envelope does not include, "
    "so the plan needs approval again. " + _OUTSIDE
)
DETAIL_OUT_OF_SCOPE = (
    "The follow-up asks for material outside the public scope, so the plan needs approval again. "
    + _OUTSIDE
)
DETAIL_SPEND_HOLD = (
    "The follow-up spend cap is reached, so this round was not run. "
    "No further search runs until you choose."
)

# Words a narrowing may add. Anything else, unless it is already in the
# question or a four-digit year, is a wider scope and waits for a person.
_CONSTRAINT_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "or",
        "the",
        "of",
        "in",
        "on",
        "for",
        "to",
        "from",
        "between",
        "since",
        "until",
        "after",
        "before",
        "only",
        "excluding",
        "except",
        "within",
        "via",
        "peer-reviewed",
        "peer",
        "reviewed",
        "journal",
        "journals",
        "article",
        "articles",
        "study",
        "studies",
        "public",
        "scholarly",
        "source",
        "sources",
        "year",
        "years",
    }
)

# Extra scope text that names a wider universe than public scholarly sources.
# A hit is widening unless every word of the hit is already in the question.
_WIDENING = re.compile(
    r"\b("
    r"news|blogs?|wikipedia|reddit|twitter|facebook|"
    r"social media|general web|the web|any source|all sources|"
    r"the internet|newspapers?|podcasts?"
    r")\b",
    re.IGNORECASE,
)
_TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)?")
_YEAR = re.compile(r"^\d{4}$")


@dataclass(frozen=True)
class EnvelopeVerdict:
    """Whether one revised plan stays inside the granted envelope."""

    allowed: bool
    code: str
    detail: str


def envelope_phrase(content_hash: str) -> str:
    """The reason recorded when code auto-approves under an envelope."""
    return f"{APPROVED_UNDER_ENVELOPE} {content_hash}"


def envelope_content_hash(
    *,
    rounds: int,
    budget_usd: float,
    scope: str,
    question: str,
    adapters: list[str],
    approver: str,
    reason: str,
    plan_hash: str,
) -> str:
    """Hash the grant. Later counters (rounds used, spend) are not part of it."""
    payload = {
        "adapters": list(adapters),
        "approver": approver,
        "budget_usd": f"{float(budget_usd):.4f}",
        "plan_hash": plan_hash,
        "question": question,
        "reason": reason,
        "rounds": rounds,
        "scope": scope,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def resolve_grant(
    policy: Policy,
    *,
    allow_follow_ups: int | None,
    follow_up_budget: float | None,
) -> tuple[int, float]:
    """Resolve the envelope a human approval grants.

    ``(0, 0.0)`` grants nothing. ``None`` for both arguments uses the policy,
    which ships with the envelope off. An explicit ``0`` grants nothing even
    when the policy would grant one, so a researcher can opt out of a run.
    """
    loops = policy.loops
    round_cap = loops.max_follow_up_rounds
    if loops.follow_up_envelope_rounds > 0:
        round_cap = min(round_cap, loops.follow_up_envelope_rounds)
    budget_cap = policy.budget.per_run_cost_ceiling_usd
    if loops.follow_up_envelope_budget_usd > 0:
        policy_budget = loops.follow_up_envelope_budget_usd
        budget_cap = policy_budget if budget_cap is None else min(budget_cap, policy_budget)

    if allow_follow_ups is None and follow_up_budget is None:
        if not loops.follow_up_envelope:
            return 0, 0.0
        allow_follow_ups = loops.follow_up_envelope_rounds
        follow_up_budget = loops.follow_up_envelope_budget_usd

    if allow_follow_ups is None:
        if not loops.follow_up_envelope:
            raise GovernanceError("A follow-up budget needs --allow-follow-ups")
        allow_follow_ups = loops.follow_up_envelope_rounds

    if isinstance(allow_follow_ups, bool) or not isinstance(allow_follow_ups, int):
        raise GovernanceError("--allow-follow-ups must be a whole number of rounds")
    if allow_follow_ups < 0:
        raise GovernanceError("--allow-follow-ups cannot be negative")
    if allow_follow_ups == 0:
        if follow_up_budget not in (None, 0, 0.0):
            raise GovernanceError("A follow-up budget needs --allow-follow-ups of at least 1")
        return 0, 0.0
    if allow_follow_ups > round_cap:
        raise GovernanceError(
            f"--allow-follow-ups cannot exceed {round_cap} (the follow-up round cap)"
        )

    if follow_up_budget is None:
        if loops.follow_up_envelope_budget_usd > 0:
            follow_up_budget = loops.follow_up_envelope_budget_usd
        else:
            raise GovernanceError("A follow-up envelope needs --follow-up-budget")
    if isinstance(follow_up_budget, bool) or not isinstance(follow_up_budget, (int, float)):
        raise GovernanceError("--follow-up-budget must be a positive amount in USD")
    if follow_up_budget <= 0:
        raise GovernanceError("--follow-up-budget must be a positive amount in USD")
    if budget_cap is not None and float(follow_up_budget) > float(budget_cap) + 1e-9:
        raise GovernanceError(f"--follow-up-budget cannot exceed {budget_cap:.2f} USD")
    return allow_follow_ups, float(follow_up_budget)


def scope_within_envelope(approved: str, revised: str, question: str) -> bool:
    """True when ``revised`` is the approved scope or a narrowing of it.

    A paraphrase that does not contain the approved wording is not inside.
    Code will not guess that two different sentences are the same question.
    """
    if text_out_of_scope(revised):
        return False
    approved_norm = " ".join(approved.split()).casefold()
    revised_norm = " ".join(revised.split()).casefold()
    if not approved_norm or revised_norm == approved_norm:
        return revised_norm == approved_norm and not _widening_hit(revised_norm, question)
    if approved_norm not in revised_norm:
        return False
    extra = revised_norm.replace(approved_norm, " ", 1)
    if _widening_hit(extra, question):
        return False
    allowed = _CONSTRAINT_WORDS | set(_tokens(question)) | set(_tokens(approved))
    for token in _tokens(extra):
        if token in allowed or _YEAR.match(token):
            continue
        return False
    return True


def revision_within_envelope(
    envelope: dict[str, object] | None,
    *,
    scope: str,
    queries: list[tuple[str, str]],
    spend_usd: float,
) -> EnvelopeVerdict | None:
    """Judge one follow-up revision. ``None`` means no envelope is active."""
    if not envelope:
        return None
    rounds = int(envelope["rounds"])
    if int(envelope.get("rounds_used", 0)) >= rounds:
        return EnvelopeVerdict(False, "rounds", DETAIL_ROUNDS)
    if text_out_of_scope(scope) or any(text_out_of_scope(query) for _adapter, query in queries):
        return EnvelopeVerdict(False, "out_of_scope", DETAIL_OUT_OF_SCOPE)
    question = str(envelope.get("question", ""))
    if not scope_within_envelope(str(envelope.get("scope", "")), scope, question):
        return EnvelopeVerdict(False, "scope", DETAIL_SCOPE)
    allowed_adapters = {str(item) for item in envelope.get("adapters", [])}  # type: ignore[union-attr]
    proposed = {adapter for adapter, _query in queries}
    if not proposed <= allowed_adapters:
        return EnvelopeVerdict(False, "adapter", DETAIL_ADAPTER)
    budget = float(envelope["budget_usd"])
    if spend_usd >= budget:
        return EnvelopeVerdict(False, "budget", DETAIL_BUDGET)
    return EnvelopeVerdict(True, "ok", "")


def report_governance_notes(
    envelope: object,
    *,
    stopped: bool = False,
    stop_note: str | None = None,
) -> tuple[str, ...]:
    """Lines a released report should show for envelope approvals and a stop.

    An auto-approval is not a store decision, so the report would otherwise
    omit it. A stop is recorded on the run; the report shows it when one is
    rendered for that state.
    """
    notes: list[str] = []
    if isinstance(envelope, dict):
        approvals = envelope.get("auto_approvals", [])
        if isinstance(approvals, list):
            for item in approvals:
                if not isinstance(item, dict):
                    continue
                reason = str(item.get("reason", "")).strip()
                if not reason:
                    continue
                approver = item.get("approver", "human")
                notes.append(f"Plan version {item.get('version')} was {reason}. Approver: {approver}.")
    if stopped:
        text = (stop_note or "").strip() or "The researcher stopped the run. No finding was written."
        notes.append(text)
    return tuple(notes)


def envelope_spend(envelope: dict[str, object], *, cost_usd: float) -> float:
    """Model spend charged to the envelope: follow-up rounds only.

    ``follow_up_spent_usd`` accumulates spend inside follow-up rounds, plus
    any round still open (``follow_up_window_start_usd``). Synthesis, draft
    review, and other work after the rounds are not envelope spend. A run
    saved before this field existed falls back to the old reading, spend
    since the first follow-up began, which overstates it.
    """
    spent_raw = envelope.get("follow_up_spent_usd")
    if spent_raw is None:
        baseline = envelope.get("follow_up_cost_usd")
        return 0.0 if baseline is None else max(0.0, cost_usd - float(baseline))  # type: ignore[arg-type]
    spent = float(spent_raw)  # type: ignore[arg-type]
    window = envelope.get("follow_up_window_start_usd")
    if window is not None:
        spent += max(0.0, cost_usd - float(window))  # type: ignore[arg-type]
    return spent


def envelope_status_lines(envelope: object, *, cost_usd: float) -> list[str]:
    """Status lines for one run. An absent envelope is reported as off."""
    if not isinstance(envelope, dict):
        return ["envelope: off"]
    spent = envelope_spend(envelope, cost_usd=cost_usd)
    adapters = envelope.get("adapters", [])
    adapter_text = ", ".join(str(item) for item in adapters) if isinstance(adapters, list) else ""
    lines = [
        "envelope: active",
        f"envelope_hash: {envelope.get('content_hash', '')}",
        f"envelope_rounds: {int(envelope.get('rounds_used', 0))}/{int(envelope.get('rounds', 0))} "
        "(plan revisions approved under the envelope)",
        _follow_up_rounds_line(envelope),
        f"envelope_spend_usd: {spent:.4f}/{float(envelope.get('budget_usd', 0.0)):.4f}",
        f"envelope_scope: {envelope.get('scope', '')}",
        f"envelope_adapters: {adapter_text}",
        f"envelope_approver: {envelope.get('approver', '')}",
    ]
    approvals = envelope.get("auto_approvals", [])
    if not isinstance(approvals, list) or not approvals:
        lines.append("auto_approved: none")
        return lines
    lines.append("auto_approved:")
    for item in approvals:
        if not isinstance(item, dict):
            continue
        lines.append(
            f"- v{item.get('version')} {item.get('plan_hash', '')} "
            f"{item.get('reason', '')} approver={item.get('approver', '')}"
        )
    return lines


def _follow_up_rounds_line(envelope: dict[str, object]) -> str:
    """Follow-up rounds that searched under the envelope, revised or not.

    ``rounds_used`` counts only plan revisions that code approved under the
    grant, so a run whose follow-ups stayed on the approved plan read
    ``0/2`` after two rounds. This line shows the rounds that actually ran.
    """
    run = envelope.get("follow_up_rounds_run")
    if run is None:
        return "envelope_follow_up_rounds_run: not recorded (run saved before this counter)"
    return f"envelope_follow_up_rounds_run: {int(run)}"  # type: ignore[arg-type]


def _tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.casefold())


def _widening_hit(text: str, question: str) -> bool:
    question_tokens = set(_tokens(question))
    for match in _WIDENING.finditer(text):
        words = set(_tokens(match.group(0)))
        if words and words <= question_tokens:
            continue
        return True
    return False
