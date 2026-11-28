"""Load and validate the versioned guardrail policy.

The policy file is the source of truth for thresholds and caps. Agents cannot
write it. ``load_policy`` rejects unknown keys, illegal ceilings, and weights
that do not form a score.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class PolicyError(ValueError):
    """The policy file is missing, mistyped, or breaks a governance rule."""


_TIERS = {"T1", "T2", "T3"}

_SECTIONS = {
    "sufficiency",
    "tiers",
    "credibility",
    "currency",
    "budget",
    "run_log",
    "plan_search",
    "loops",
    "critic",
    "models",
    "retrieval",
    "chunking",
    "embeddings",
    "extraction",
}

# Per-call model log written beside events.jsonl. ``summary`` is one JSONL
# line per call. ``full`` also stores the redacted prompt and response.
# ``off`` writes nothing. Commands may override this with --call-log.
CALL_LOG_MODES = ("off", "summary", "full")

_SECTION_KEYS: dict[str, set[str]] = {
    "sufficiency": {
        "provisional",
        "min_independent_sources",
        "min_credibility",
        "count_source_types",
    },
    "tiers": {
        "provisional",
        "peer_reviewed_ceiling",
        "preprint_ceiling",
        "working_paper_ceiling",
        "scholarly_book_ceiling",
        "missing_metadata_ceiling",
    },
    "credibility": {
        "provisional",
        "cutoff",
        "weight_peer_review",
        "weight_venue",
        "weight_recency",
        "weight_independence",
    },
    "currency": {"provisional", "window_days"},
    "budget": {
        "provisional",
        "per_run_cost_ceiling_usd",
        "per_run_token_ceiling",
        "wall_clock_seconds",
    },
    "run_log": {"provisional", "retention_days", "redact", "call_log"},
    "plan_search": {
        "provisional",
        "depth",
        "beam",
        "branching_factor",
        "max_plans",
        "max_calls",
        "max_seconds",
        "code_weight",
        "critic_weight",
        "prune_below",
        "accept_at",
    },
    "loops": {
        "provisional",
        "max_follow_up_rounds",
        "max_draft_revisions",
        "follow_up_envelope",
        "follow_up_envelope_rounds",
        "follow_up_envelope_budget_usd",
        "settled_contradictions",
        "decided_contradictions",
    },
    "critic": {"provisional", "model_family", "generator_model_family"},
    "retrieval": {
        "provisional",
        "openalex_api_base",
        "zotero_api_base",
        "openalex_mailto",
        "missing_adapter",
    },
    "chunking": {
        "provisional",
        "min_tokens",
        "max_tokens",
        "overlap_tokens",
        "top_k",
    },
    "embeddings": {"provisional", "provider", "model", "dimension"},
    "extraction": {"provisional", "max_concurrency"},
}

_MODEL_AGENTS = ("researcher", "synthesizer", "extractor_evaluator", "critic")
_MODEL_KEYS = {
    "provider",
    "family",
    "model",
    "temperature",
    "api_base",
    "input_usd_per_mtok",
    "output_usd_per_mtok",
    "supports_temperature",
    "effort",
    "request_timeout_seconds",
    "structured_output",
}

# Read timeout for a model call when [models.*] does not set one. Retrieval
# (OpenAlex, Zotero) keeps the transport's 30-second default.
DEFAULT_LLM_TIMEOUT_SECONDS = 300.0

# Effort levels each provider accepts. Anthropic: output_config.effort
# (https://platform.claude.com/docs/en/build-with-claude/effort). xAI:
# reasoning.effort on the Responses API, no "max"
# (https://docs.x.ai/developers/model-capabilities/text/reasoning).
EFFORT_LEVELS: dict[str, tuple[str, ...]] = {
    "anthropic": ("low", "medium", "high", "xhigh", "max"),
    "xai": ("low", "medium", "high", "xhigh"),
}
_PROVIDERS = {"anthropic", "xai"}
_EMBEDDING_PROVIDERS = {"deterministic", "sentence-transformers"}
_PLACEHOLDER_TOKENS = ("placeholder", "changeme", "todo")


@dataclass(frozen=True)
class SufficiencyPolicy:
    """Three-source rule. ``count_source_types`` is an open decision."""

    provisional: bool
    min_independent_sources: int
    min_credibility: float
    count_source_types: bool


@dataclass(frozen=True)
class TierPolicy:
    """Tier ceilings. Scholarly books are provisional."""

    provisional: bool
    peer_reviewed_ceiling: str
    preprint_ceiling: str
    working_paper_ceiling: str
    scholarly_book_ceiling: str
    missing_metadata_ceiling: str


@dataclass(frozen=True)
class CredibilityPolicy:
    """Uncalibrated credibility weights. The cutoff is what the gate reads."""

    provisional: bool
    cutoff: float
    weight_peer_review: float
    weight_venue: float
    weight_recency: float
    weight_independence: float


@dataclass(frozen=True)
class CurrencyPolicy:
    """Currency window. ``window_days`` is None until the open decision is made."""

    provisional: bool
    window_days: int | None = None


@dataclass(frozen=True)
class BudgetPolicy:
    """Per-run ceilings. A limit that is None is not enforced.

    ``per_run_cost_ceiling_usd`` is checked against the estimated spend before
    every model call. ``wall_clock_seconds`` counts active controller time, not
    time spent waiting for a person.
    """

    provisional: bool
    per_run_cost_ceiling_usd: float | None = None
    per_run_token_ceiling: int | None = None
    wall_clock_seconds: int | None = None


@dataclass(frozen=True)
class RunLogPolicy:
    """Run-log retention, redaction, and the per-call model log.

    ``retention_days`` is how long ``krios prune-logs`` keeps a finished run's
    ``events.jsonl`` and its per-call log. None keeps logs forever. ``redact``
    scrubs secrets and email addresses from each event before it is written.
    ``call_log`` is ``off``, ``summary``, or ``full``. Summary writes one line
    per model call. Full also writes the redacted prompt and response. The
    per-call log is always scrubbed, whichever mode is selected.
    """

    provisional: bool
    retention_days: int | None = None
    redact: bool = False
    call_log: str = "summary"


@dataclass(frozen=True)
class PlanSearchPolicy:
    """Plan-search caps. Score = code_weight * code + critic_weight * critic."""

    provisional: bool
    depth: int
    beam: int
    branching_factor: int
    max_plans: int
    max_calls: int
    max_seconds: int
    code_weight: float
    critic_weight: float
    prune_below: float
    accept_at: float


@dataclass(frozen=True)
class LoopPolicy:
    """Continue rounds, draft revisions, and the optional follow-up envelope.

    ``follow_up_envelope`` grants the rounds and budget below on every plan
    approval. It ships false, so each revised plan still waits for a person.
    A true value requires a positive round count at or below
    ``max_follow_up_rounds`` and a positive budget that does not exceed the
    per-run cost ceiling. The CLI can grant a smaller envelope for one
    approval without turning this on. See ``krios.shuriken.envelope``.
    """

    provisional: bool
    max_follow_up_rounds: int
    max_draft_revisions: int
    follow_up_envelope: bool = False
    follow_up_envelope_rounds: int = 0
    follow_up_envelope_budget_usd: float = 0.0
    # What a new contradiction does on a claim that already has a recorded
    # human decision. "qualify" attaches a non-material pair as a qualifier
    # under that decision and batches materially new pairs into one card per
    # claim. "card" keeps the old behavior: one blocking card per new pair.
    settled_contradictions: str = "qualify"
    # What a recorded human decision on a genuine_contradiction card does to
    # the claim. "keep_contested" (the default) resolves the pair, so it is not
    # reopened, and keeps the claim contested with the decision attached, so it
    # cannot be High. "clear" is the pre-1.2 behavior: the decision clears the
    # contest and the claim is regraded as if it had never been contested.
    decided_contradictions: str = "keep_contested"


@dataclass(frozen=True)
class CriticPolicy:
    """The Critic's model family must differ from the generators' family."""

    provisional: bool
    model_family: str
    generator_model_family: str


@dataclass(frozen=True)
class ModelSpec:
    """One agent's provider, family, and model id."""

    provider: str
    family: str
    model: str
    temperature: float
    api_base: str | None = None
    # USD per million tokens. None means the cost meter uses its conservative
    # fallback price for that direction.
    input_usd_per_mtok: float | None = None
    output_usd_per_mtok: float | None = None
    # False when the provider rejects a temperature for this model. The
    # client then omits the field and the model runs at its own default.
    supports_temperature: bool = True
    # Reasoning effort sent to the provider. None leaves the provider default.
    effort: str | None = None
    # Socket timeout for one model call, in seconds.
    request_timeout_seconds: float = DEFAULT_LLM_TIMEOUT_SECONDS
    # Send each call's JSON Schema so the provider returns bare JSON.
    structured_output: bool = True


@dataclass(frozen=True)
class ModelsPolicy:
    """Per-agent model configuration. Ids are real and overridable."""

    provisional: bool
    researcher: ModelSpec
    synthesizer: ModelSpec
    extractor_evaluator: ModelSpec
    critic: ModelSpec


@dataclass(frozen=True)
class RetrievalPolicy:
    """Public API bases and how a missing source adapter is treated.

    ``openalex_mailto`` may be empty. ``OPENALEX_MAILTO`` overrides it, and the
    CLI flag overrides both. An empty value does not load OpenAlex.
    ``missing_adapter`` is ``block`` or ``warn``.
    """

    provisional: bool
    openalex_api_base: str
    zotero_api_base: str
    openalex_mailto: str = ""
    missing_adapter: str = "block"


@dataclass(frozen=True)
class ChunkingPolicy:
    """Chunk size targets. Tokens are whitespace-separated words."""

    provisional: bool
    min_tokens: int
    max_tokens: int
    overlap_tokens: int
    top_k: int


@dataclass(frozen=True)
class EmbeddingsPolicy:
    """Which embedder to construct. The deterministic one is the offline default."""

    provisional: bool
    provider: str
    model: str
    dimension: int


@dataclass(frozen=True)
class ExtractionPolicy:
    """Bound on parallel Extractor-Evaluator calls."""

    provisional: bool
    max_concurrency: int


@dataclass(frozen=True)
class Policy:
    """Typed guardrail policy."""

    schema_version: int
    sufficiency: SufficiencyPolicy
    tiers: TierPolicy
    credibility: CredibilityPolicy
    currency: CurrencyPolicy
    budget: BudgetPolicy
    run_log: RunLogPolicy
    plan_search: PlanSearchPolicy
    loops: LoopPolicy
    critic: CriticPolicy
    models: ModelsPolicy
    retrieval: RetrievalPolicy
    chunking: ChunkingPolicy
    embeddings: EmbeddingsPolicy
    extraction: ExtractionPolicy


def default_policy_path() -> Path:
    """Resolve the policy file from ``KRIOS_POLICY`` or the repo ``config/`` directory."""
    env = os.environ.get("KRIOS_POLICY")
    if env:
        return Path(env)
    bundled = Path(__file__).resolve().parents[2] / "config" / "policy.toml"
    if bundled.is_file():
        return bundled
    cwd = Path.cwd() / "config" / "policy.toml"
    if cwd.is_file():
        return cwd
    raise PolicyError("policy file not found; set KRIOS_POLICY or add config/policy.toml")


def load_policy(path: str | Path | None = None) -> Policy:
    """Load ``path`` (or the default file) and validate it."""
    policy_path = Path(path) if path is not None else default_policy_path()
    if not policy_path.is_file():
        raise PolicyError(f"policy file not found: {policy_path}")
    with policy_path.open("rb") as handle:
        raw = tomllib.load(handle)
    return policy_from_mapping(raw)


def policy_from_mapping(raw: MappingLike) -> Policy:
    """Build a policy from a parsed mapping. Used by ``load_policy`` and tests."""
    if not isinstance(raw, dict):
        raise PolicyError("policy root must be a table")
    unknown = set(raw) - _SECTIONS - {"schema_version"}
    if unknown:
        raise PolicyError(f"unknown policy keys: {sorted(unknown)}")
    for section, allowed in _SECTION_KEYS.items():
        block = raw.get(section, {})
        if not isinstance(block, dict):
            raise PolicyError(f"[{section}] must be a table")
        if section == "models":
            _reject_unknown_model_keys(block)
            continue
        extra = set(block) - allowed
        if extra:
            raise PolicyError(f"unknown keys in [{section}]: {sorted(extra)}")
    policy = Policy(
        schema_version=_need_int(raw, "schema_version"),
        sufficiency=_sufficiency(raw.get("sufficiency", {})),
        tiers=_tiers(raw.get("tiers", {})),
        credibility=_credibility(raw.get("credibility", {})),
        currency=_currency(raw.get("currency", {})),
        budget=_budget(raw.get("budget", {})),
        run_log=_run_log(raw.get("run_log", {})),
        plan_search=_plan_search(raw.get("plan_search", {})),
        loops=_loops(raw.get("loops", {})),
        critic=_critic(raw.get("critic", {})),
        models=_models(raw.get("models", {})),
        retrieval=_retrieval(raw.get("retrieval", {})),
        chunking=_chunking(raw.get("chunking", {})),
        embeddings=_embeddings(raw.get("embeddings", {})),
        extraction=_extraction(raw.get("extraction", {})),
    )
    validate_policy(policy)
    return policy


def validate_policy(policy: Policy) -> None:
    """Raise ``PolicyError`` when a rule, not a placeholder, is broken."""
    if policy.schema_version != 1:
        raise PolicyError(f"unsupported schema_version {policy.schema_version}")
    _check_unit("sufficiency.min_credibility", policy.sufficiency.min_credibility)
    _check_unit("credibility.cutoff", policy.credibility.cutoff)
    if policy.sufficiency.min_independent_sources < 1:
        raise PolicyError("min_independent_sources must be at least 1")
    for name, ceiling in (
        ("preprint_ceiling", policy.tiers.preprint_ceiling),
        ("working_paper_ceiling", policy.tiers.working_paper_ceiling),
    ):
        if ceiling not in _TIERS:
            raise PolicyError(f"{name} must be T1, T2, or T3")
        if ceiling == "T1":
            raise PolicyError(f"{name} cannot be T1; preprints and working papers are capped at T2")
    for name, ceiling in (
        ("peer_reviewed_ceiling", policy.tiers.peer_reviewed_ceiling),
        ("scholarly_book_ceiling", policy.tiers.scholarly_book_ceiling),
        ("missing_metadata_ceiling", policy.tiers.missing_metadata_ceiling),
    ):
        if ceiling not in _TIERS:
            raise PolicyError(f"{name} must be T1, T2, or T3")
    weights = (
        policy.credibility.weight_peer_review,
        policy.credibility.weight_venue,
        policy.credibility.weight_recency,
        policy.credibility.weight_independence,
    )
    for weight in weights:
        _check_unit("credibility weight", weight)
    if abs(sum(weights) - 1.0) > 1e-6:
        raise PolicyError("credibility weights must sum to 1")
    search = policy.plan_search
    for name, value in (
        ("depth", search.depth),
        ("beam", search.beam),
        ("branching_factor", search.branching_factor),
        ("max_plans", search.max_plans),
        ("max_calls", search.max_calls),
        ("max_seconds", search.max_seconds),
    ):
        if value < 1:
            raise PolicyError(f"plan_search.{name} must be positive")
    _check_unit("code_weight", search.code_weight)
    _check_unit("critic_weight", search.critic_weight)
    if abs(search.code_weight + search.critic_weight - 1.0) > 1e-6:
        raise PolicyError("plan search weights must sum to 1")
    if not 0.0 <= search.prune_below < search.accept_at <= 1.0:
        raise PolicyError("prune_below must be below accept_at, and both must be in 0..1")
    if policy.loops.max_follow_up_rounds < 0 or policy.loops.max_draft_revisions < 0:
        raise PolicyError("loop caps cannot be negative")
    _validate_envelope(policy)
    if policy.currency.window_days is not None and policy.currency.window_days < 1:
        raise PolicyError("currency.window_days must be a positive integer when set")
    if policy.budget.per_run_token_ceiling is not None and policy.budget.per_run_token_ceiling < 1:
        raise PolicyError("per_run_token_ceiling must be a positive integer when set")
    if policy.budget.per_run_cost_ceiling_usd is not None and policy.budget.per_run_cost_ceiling_usd <= 0:
        raise PolicyError("per_run_cost_ceiling_usd must be positive when set")
    if policy.budget.wall_clock_seconds is not None and policy.budget.wall_clock_seconds < 1:
        raise PolicyError("wall_clock_seconds must be a positive integer when set")
    if policy.run_log.retention_days is not None and policy.run_log.retention_days < 1:
        raise PolicyError("retention_days must be a positive integer when set")
    if policy.run_log.call_log not in CALL_LOG_MODES:
        raise PolicyError("run_log.call_log must be off, summary, or full")
    if policy.critic.model_family == policy.critic.generator_model_family:
        raise PolicyError("the Critic must use a different model family from the agents it reviews")
    _validate_models(policy)
    _validate_retrieval(policy)
    _validate_chunking(policy)
    _validate_embeddings(policy)
    if policy.extraction.max_concurrency < 1:
        raise PolicyError("extraction.max_concurrency must be at least 1")


# tomllib returns dict[str, Any]. Alias kept local so the signature reads clearly.
MappingLike = dict[str, Any]


def _sufficiency(block: dict[str, Any]) -> SufficiencyPolicy:
    return SufficiencyPolicy(
        provisional=_need_bool(block, "provisional"),
        min_independent_sources=_need_int(block, "min_independent_sources"),
        min_credibility=_need_float(block, "min_credibility"),
        count_source_types=_need_bool(block, "count_source_types"),
    )


def _tiers(block: dict[str, Any]) -> TierPolicy:
    return TierPolicy(
        provisional=_need_bool(block, "provisional"),
        peer_reviewed_ceiling=_need_str(block, "peer_reviewed_ceiling"),
        preprint_ceiling=_need_str(block, "preprint_ceiling"),
        working_paper_ceiling=_need_str(block, "working_paper_ceiling"),
        scholarly_book_ceiling=_need_str(block, "scholarly_book_ceiling"),
        missing_metadata_ceiling=_need_str(block, "missing_metadata_ceiling"),
    )


def _credibility(block: dict[str, Any]) -> CredibilityPolicy:
    return CredibilityPolicy(
        provisional=_need_bool(block, "provisional"),
        cutoff=_need_float(block, "cutoff"),
        weight_peer_review=_need_float(block, "weight_peer_review"),
        weight_venue=_need_float(block, "weight_venue"),
        weight_recency=_need_float(block, "weight_recency"),
        weight_independence=_need_float(block, "weight_independence"),
    )


def _currency(block: dict[str, Any]) -> CurrencyPolicy:
    return CurrencyPolicy(
        provisional=_need_bool(block, "provisional"),
        window_days=_optional_int(block, "window_days"),
    )


def _budget(block: dict[str, Any]) -> BudgetPolicy:
    return BudgetPolicy(
        provisional=_need_bool(block, "provisional"),
        per_run_cost_ceiling_usd=_optional_float(block, "per_run_cost_ceiling_usd"),
        per_run_token_ceiling=_optional_int(block, "per_run_token_ceiling"),
        wall_clock_seconds=_optional_int(block, "wall_clock_seconds"),
    )


def _run_log(block: dict[str, Any]) -> RunLogPolicy:
    return RunLogPolicy(
        provisional=_need_bool(block, "provisional"),
        retention_days=_optional_int(block, "retention_days"),
        redact=_optional_bool(block, "redact", default=False),
        call_log=_call_log_mode(block),
    )


def _call_log_mode(block: dict[str, Any]) -> str:
    if "call_log" not in block:
        return "summary"
    value = block["call_log"]
    if not isinstance(value, str) or value not in CALL_LOG_MODES:
        raise PolicyError("run_log.call_log must be off, summary, or full")
    return value


def _plan_search(block: dict[str, Any]) -> PlanSearchPolicy:
    return PlanSearchPolicy(
        provisional=_need_bool(block, "provisional"),
        depth=_need_int(block, "depth"),
        beam=_need_int(block, "beam"),
        branching_factor=_need_int(block, "branching_factor"),
        max_plans=_need_int(block, "max_plans"),
        max_calls=_need_int(block, "max_calls"),
        max_seconds=_need_int(block, "max_seconds"),
        code_weight=_need_float(block, "code_weight"),
        critic_weight=_need_float(block, "critic_weight"),
        prune_below=_need_float(block, "prune_below"),
        accept_at=_need_float(block, "accept_at"),
    )


def _loops(block: dict[str, Any]) -> LoopPolicy:
    rounds = _optional_int(block, "follow_up_envelope_rounds")
    budget = _optional_float(block, "follow_up_envelope_budget_usd")
    return LoopPolicy(
        provisional=_need_bool(block, "provisional"),
        max_follow_up_rounds=_need_int(block, "max_follow_up_rounds"),
        max_draft_revisions=_need_int(block, "max_draft_revisions"),
        follow_up_envelope=_optional_bool(block, "follow_up_envelope", default=False),
        follow_up_envelope_rounds=0 if rounds is None else rounds,
        follow_up_envelope_budget_usd=0.0 if budget is None else budget,
        settled_contradictions=_optional_choice(block, "settled_contradictions", {"qualify", "card"}, "qualify"),
        decided_contradictions=_optional_choice(
            block, "decided_contradictions", {"keep_contested", "clear"}, "keep_contested"
        ),
    )


def _validate_envelope(policy: Policy) -> None:
    """The envelope is off unless the file opts in, and then it stays bounded."""
    loops = policy.loops
    if loops.follow_up_envelope_rounds < 0 or loops.follow_up_envelope_budget_usd < 0:
        raise PolicyError("follow-up envelope rounds and budget cannot be negative")
    if loops.follow_up_envelope_rounds > loops.max_follow_up_rounds:
        raise PolicyError("follow_up_envelope_rounds cannot exceed max_follow_up_rounds")
    ceiling = policy.budget.per_run_cost_ceiling_usd
    if ceiling is not None and loops.follow_up_envelope_budget_usd > ceiling:
        raise PolicyError(
            "follow_up_envelope_budget_usd cannot exceed per_run_cost_ceiling_usd"
        )
    if not loops.follow_up_envelope:
        return
    if loops.follow_up_envelope_rounds < 1:
        raise PolicyError("follow_up_envelope requires follow_up_envelope_rounds of at least 1")
    if loops.follow_up_envelope_budget_usd <= 0:
        raise PolicyError("follow_up_envelope requires a positive follow_up_envelope_budget_usd")


def _critic(block: dict[str, Any]) -> CriticPolicy:
    return CriticPolicy(
        provisional=_need_bool(block, "provisional"),
        model_family=_need_str(block, "model_family"),
        generator_model_family=_need_str(block, "generator_model_family"),
    )


def _reject_unknown_model_keys(block: dict[str, Any]) -> None:
    extra = set(block) - {"provisional", *_MODEL_AGENTS}
    if extra:
        raise PolicyError(f"unknown keys in [models]: {sorted(extra)}")


def _models(block: dict[str, Any]) -> ModelsPolicy:
    return ModelsPolicy(
        provisional=_need_bool(block, "provisional"),
        researcher=_model_spec(block.get("researcher"), "researcher"),
        synthesizer=_model_spec(block.get("synthesizer"), "synthesizer"),
        extractor_evaluator=_model_spec(block.get("extractor_evaluator"), "extractor_evaluator"),
        critic=_model_spec(block.get("critic"), "critic"),
    )


def _model_spec(block: Any, name: str) -> ModelSpec:
    if not isinstance(block, dict):
        raise PolicyError(f"[models.{name}] must be a table")
    extra = set(block) - _MODEL_KEYS
    if extra:
        raise PolicyError(f"unknown keys in [models.{name}]: {sorted(extra)}")
    api_base = block.get("api_base")
    if api_base is not None and (not isinstance(api_base, str) or not api_base.strip()):
        raise PolicyError(f"models.{name}.api_base must be a non-empty string when set")
    return ModelSpec(
        provider=_need_str(block, "provider"),
        family=_need_str(block, "family"),
        model=_need_str(block, "model"),
        temperature=_need_float(block, "temperature"),
        api_base=api_base.strip() if isinstance(api_base, str) else None,
        input_usd_per_mtok=_optional_float(block, "input_usd_per_mtok"),
        output_usd_per_mtok=_optional_float(block, "output_usd_per_mtok"),
        supports_temperature=_optional_bool(block, "supports_temperature", default=True),
        effort=_optional_effort(block, name),
        request_timeout_seconds=_timeout(block),
        structured_output=_optional_bool(block, "structured_output", default=True),
    )


def _timeout(block: dict[str, Any]) -> float:
    value = _optional_float(block, "request_timeout_seconds")
    return DEFAULT_LLM_TIMEOUT_SECONDS if value is None else value


def _optional_effort(block: dict[str, Any], name: str) -> str | None:
    if "effort" not in block:
        return None
    value = block["effort"]
    if not isinstance(value, str) or not value.strip():
        raise PolicyError(f"models.{name}.effort must be a string such as \"high\" when set")
    return value.strip().lower()


def _retrieval(block: dict[str, Any]) -> RetrievalPolicy:
    return RetrievalPolicy(
        provisional=_need_bool(block, "provisional"),
        openalex_api_base=_need_str(block, "openalex_api_base"),
        zotero_api_base=_need_str(block, "zotero_api_base"),
        openalex_mailto=_optional_str(block, "openalex_mailto"),
        missing_adapter=_optional_choice(block, "missing_adapter", {"block", "warn"}, "block"),
    )


def _chunking(block: dict[str, Any]) -> ChunkingPolicy:
    return ChunkingPolicy(
        provisional=_need_bool(block, "provisional"),
        min_tokens=_need_int(block, "min_tokens"),
        max_tokens=_need_int(block, "max_tokens"),
        overlap_tokens=_need_int(block, "overlap_tokens"),
        top_k=_need_int(block, "top_k"),
    )


def _embeddings(block: dict[str, Any]) -> EmbeddingsPolicy:
    return EmbeddingsPolicy(
        provisional=_need_bool(block, "provisional"),
        provider=_need_str(block, "provider"),
        model=_need_str(block, "model"),
        dimension=_need_int(block, "dimension"),
    )


def _extraction(block: dict[str, Any]) -> ExtractionPolicy:
    return ExtractionPolicy(
        provisional=_need_bool(block, "provisional"),
        max_concurrency=_need_int(block, "max_concurrency"),
    )


def _validate_models(policy: Policy) -> None:
    specs = {
        "researcher": policy.models.researcher,
        "synthesizer": policy.models.synthesizer,
        "extractor_evaluator": policy.models.extractor_evaluator,
        "critic": policy.models.critic,
    }
    for name, spec in specs.items():
        if spec.provider not in _PROVIDERS:
            raise PolicyError(f"models.{name}.provider must be anthropic or xai")
        if spec.family != spec.provider:
            raise PolicyError(f"models.{name}.family must match its provider")
        lowered = spec.model.lower()
        if any(token in lowered for token in _PLACEHOLDER_TOKENS):
            raise PolicyError(f"models.{name}.model must be a real model id, not a placeholder")
        if spec.api_base is not None and not spec.api_base.startswith("https://"):
            raise PolicyError(f"models.{name}.api_base must use https")
        for key, price in (
            ("input_usd_per_mtok", spec.input_usd_per_mtok),
            ("output_usd_per_mtok", spec.output_usd_per_mtok),
        ):
            if price is not None and price < 0:
                raise PolicyError(f"models.{name}.{key} cannot be negative")
        if spec.request_timeout_seconds <= 0:
            raise PolicyError(f"models.{name}.request_timeout_seconds must be positive")
        if spec.effort is not None:
            allowed = EFFORT_LEVELS.get(spec.provider, ())
            if spec.effort not in allowed:
                raise PolicyError(
                    f"models.{name}.effort must be one of {', '.join(allowed)} for {spec.provider}; "
                    f"got {spec.effort!r}"
                )
    if policy.models.critic.api_base is None:
        raise PolicyError("models.critic.api_base is required")
    if policy.models.critic.family != policy.critic.model_family:
        raise PolicyError("critic model family must match [critic].model_family")
    generators = (
        ("researcher", policy.models.researcher),
        ("synthesizer", policy.models.synthesizer),
        ("extractor_evaluator", policy.models.extractor_evaluator),
    )
    for name, spec in generators:
        if spec.family != policy.critic.generator_model_family:
            raise PolicyError(
                f"models.{name}.family must match [critic].generator_model_family"
            )
        if spec.family == policy.critic.model_family:
            raise PolicyError(
                "the Critic must use a different model family from the agents it reviews"
            )
    for name, spec in (
        ("extractor_evaluator", policy.models.extractor_evaluator),
        ("critic", policy.models.critic),
    ):
        if spec.temperature != 0:
            raise PolicyError(f"models.{name}.temperature must be 0")
    for name, spec in (
        ("researcher", policy.models.researcher),
        ("synthesizer", policy.models.synthesizer),
    ):
        _check_unit(f"models.{name}.temperature", spec.temperature)


def _validate_retrieval(policy: Policy) -> None:
    for name, base in (
        ("openalex_api_base", policy.retrieval.openalex_api_base),
        ("zotero_api_base", policy.retrieval.zotero_api_base),
    ):
        if not base.startswith("https://"):
            raise PolicyError(f"retrieval.{name} must use https")
    if policy.retrieval.missing_adapter not in {"block", "warn"}:
        raise PolicyError("retrieval.missing_adapter must be block or warn")
    mailto = policy.retrieval.openalex_mailto
    if mailto and not _looks_like_email(mailto):
        raise PolicyError("retrieval.openalex_mailto must be an email address when set")


def _looks_like_email(value: str) -> bool:
    """A single @ and a dotted domain. This does not prove the mailbox exists."""
    if " " in value or value.count("@") != 1:
        return False
    local, _, domain = value.partition("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def _validate_chunking(policy: Policy) -> None:
    chunking = policy.chunking
    if chunking.min_tokens < 1 or chunking.max_tokens < 1:
        raise PolicyError("chunk token bounds must be positive")
    if chunking.min_tokens > chunking.max_tokens:
        raise PolicyError("chunking.min_tokens cannot exceed max_tokens")
    if chunking.overlap_tokens < 0 or chunking.overlap_tokens >= chunking.max_tokens:
        raise PolicyError("chunking.overlap_tokens must be zero or more and below max_tokens")
    if chunking.top_k < 1:
        raise PolicyError("chunking.top_k must be at least 1")


def _validate_embeddings(policy: Policy) -> None:
    if policy.embeddings.provider not in _EMBEDDING_PROVIDERS:
        raise PolicyError("embeddings.provider must be deterministic or sentence-transformers")
    if policy.embeddings.dimension < 1:
        raise PolicyError("embeddings.dimension must be at least 1")


def _need_bool(block: dict[str, Any], key: str) -> bool:
    value = _need(block, key)
    if not isinstance(value, bool):
        raise PolicyError(f"{key} must be a boolean")
    return value


def _need_int(block: dict[str, Any], key: str) -> int:
    value = _need(block, key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise PolicyError(f"{key} must be an integer")
    return value


def _need_float(block: dict[str, Any], key: str) -> float:
    value = _need(block, key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PolicyError(f"{key} must be a number")
    return float(value)


def _need_str(block: dict[str, Any], key: str) -> str:
    value = _need(block, key)
    if not isinstance(value, str) or not value.strip():
        raise PolicyError(f"{key} must be a non-empty string")
    return value


def _optional_str(block: dict[str, Any], key: str) -> str:
    if key not in block or block[key] is None:
        return ""
    value = block[key]
    if not isinstance(value, str):
        raise PolicyError(f"{key} must be a string when set")
    return value.strip()


def _optional_choice(block: dict[str, Any], key: str, allowed: set[str], default: str) -> str:
    if key not in block or block[key] is None:
        return default
    value = block[key]
    if not isinstance(value, str) or value.strip() not in allowed:
        choices = ", ".join(sorted(allowed))
        raise PolicyError(f"{key} must be one of {choices}")
    return value.strip()


def _optional_int(block: dict[str, Any], key: str) -> int | None:
    if key not in block:
        return None
    value = block[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise PolicyError(f"{key} must be an integer when set")
    return value


def _optional_bool(block: dict[str, Any], key: str, *, default: bool) -> bool:
    if key not in block:
        return default
    value = block[key]
    if not isinstance(value, bool):
        raise PolicyError(f"{key} must be a boolean when set")
    return value


def _optional_float(block: dict[str, Any], key: str) -> float | None:
    if key not in block:
        return None
    value = block[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PolicyError(f"{key} must be a number when set")
    return float(value)


def _need(block: dict[str, Any], key: str) -> Any:
    if key not in block:
        raise PolicyError(f"missing required policy key {key}")
    return block[key]


def _check_unit(name: str, value: float) -> None:
    if not 0.0 <= value <= 1.0:
        raise PolicyError(f"{name} must be between 0 and 1")
