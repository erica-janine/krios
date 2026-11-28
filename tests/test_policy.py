"""Policy file: typed defaults, provisional placeholders, and rejected edits."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from krios.policy import PolicyError, load_policy, policy_from_mapping
from krios.sufficiency import SufficiencyConfig


def test_shipped_policy_matches_the_p1_rules() -> None:
    policy = load_policy()
    assert policy.schema_version == 1
    assert policy.sufficiency.provisional is True
    assert policy.sufficiency.min_independent_sources == 3
    assert policy.sufficiency.min_credibility == 0.6
    assert policy.sufficiency.count_source_types is False
    assert policy.credibility.cutoff == 0.6
    assert policy.credibility.provisional is True
    assert policy.tiers.preprint_ceiling == "T2"
    assert policy.tiers.working_paper_ceiling == "T2"
    assert policy.tiers.scholarly_book_ceiling == "T2"
    assert policy.tiers.provisional is True
    assert policy.currency.provisional is True
    assert policy.currency.window_days is None
    # Decided 2026-11-25: $5 proving-run ceiling, 30 minutes, 90-day logs.
    assert policy.budget.provisional is False
    assert policy.budget.per_run_cost_ceiling_usd == 5.0
    assert policy.budget.per_run_token_ceiling is None
    assert policy.budget.wall_clock_seconds == 1800
    assert policy.run_log.provisional is False
    assert policy.run_log.retention_days == 90
    assert policy.run_log.redact is True
    assert policy.run_log.call_log == "summary"
    search = policy.plan_search
    assert search.depth == 2
    assert search.beam == 2
    assert search.branching_factor == 3
    assert search.max_plans == 9
    assert search.max_calls == 25
    assert search.max_seconds == 180
    assert search.code_weight == pytest.approx(0.8)
    assert search.critic_weight == pytest.approx(0.2)
    assert search.prune_below == pytest.approx(0.40)
    assert search.accept_at == pytest.approx(0.70)
    assert policy.loops.max_follow_up_rounds == 2
    assert policy.loops.max_draft_revisions == 2
    # The follow-up envelope ships off. Every revised plan still waits.
    assert policy.loops.follow_up_envelope is False
    assert policy.loops.follow_up_envelope_rounds == 0
    assert policy.loops.follow_up_envelope_budget_usd == 0.0
    assert policy.critic.model_family != policy.critic.generator_model_family


def test_sufficiency_defaults_match_the_policy() -> None:
    policy = load_policy()
    config = SufficiencyConfig()
    assert config.min_independent_sources == policy.sufficiency.min_independent_sources == 3
    assert config.min_credibility == policy.sufficiency.min_credibility == 0.6


def test_preprint_ceiling_cannot_be_t1() -> None:
    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["tiers"]["preprint_ceiling"] = "T1"
    with pytest.raises(PolicyError, match="capped at T2"):
        policy_from_mapping(raw)


def test_unknown_policy_key_is_rejected() -> None:
    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["budget"]["surprise"] = 1
    with pytest.raises(PolicyError, match="unknown keys"):
        policy_from_mapping(raw)


def test_follow_up_envelope_rejects_an_unbounded_grant() -> None:
    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["loops"]["follow_up_envelope_rounds"] = 3
    with pytest.raises(PolicyError, match="cannot exceed max_follow_up_rounds"):
        policy_from_mapping(raw)

    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["loops"]["follow_up_envelope"] = True
    with pytest.raises(PolicyError, match="at least 1"):
        policy_from_mapping(raw)

    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["loops"]["follow_up_envelope_budget_usd"] = 6
    with pytest.raises(PolicyError, match="cannot exceed per_run_cost_ceiling_usd"):
        policy_from_mapping(raw)


def test_critic_cannot_share_a_model_family() -> None:
    raw = tomllib.loads(Path("config/policy.toml").read_text(encoding="utf-8"))
    raw["critic"]["model_family"] = raw["critic"]["generator_model_family"]
    with pytest.raises(PolicyError, match="different model family"):
        policy_from_mapping(raw)
