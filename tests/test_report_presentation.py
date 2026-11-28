"""Report presentation: citations, references, the grade key, and HTML.

These tests render a draft. They do not change grades or reconciliation rules.
"""

from __future__ import annotations

from pathlib import Path

from krios.cli import main
from krios.evidence_store import Claim, Decision, EvidenceRecord, EvidenceStore, Source, Stance, StatusChange
from krios.policy import load_policy
from krios.shuriken.agents.schemas import SynthesisDraft
from krios.shuriken.report import critic_reasons_from_state, reconcile, render_report, run_identifier
from krios.shuriken.report_html import render_html
from krios.shuriken.report_view import KEY_TABLE_GROUPS, TIER_GRADE_KEY, build_report_view
from tests.test_p4 import _run_example

QUESTION = "Does a synthetic practice improve recall?"
CLAIM = "A synthetic practice improves recall."
CLAIM_ID = "claim-1"


def test_citation_includes_short_author_year_title_and_doi() -> None:
    store = _store()
    text = _render(store, _draft(), critic_accepted=True)
    assert (
        'id-0001 (T2, p. 1) — Buçinca et al., 2021, "To Trust or to Think", '
        "[doi:10.1145/3449287](https://doi.org/10.1145/3449287)"
    ) in text
    assert "https://doi.org/10.1145/3449287), [link](" not in text


def test_second_link_only_when_the_work_url_is_not_doi_org() -> None:
    store = _store()
    text = _render(store, _draft(), critic_accepted=True)
    assert (
        'id-0002 (T3, Abstract) — Chhikara, 2025, "Mind the Confidence Gap", '
        "[doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), "
        "[link](https://openreview.net/forum?id=abc)"
    ) in text


def test_references_list_each_cited_source_once() -> None:
    store = _store()
    text = _render(store, _draft(), critic_accepted=True)
    assert text.count("Zana Buçinca; Maja Barbara Malaya (2021).") == 1
    references = text.split("## References", 1)[1]
    assert "Evidence IDs: id-0001, id-0003." in references
    assert "Tier: T2." in references
    assert "Proceedings of the ACM on Human-Computer Interaction." in references
    assert "Evidence IDs: id-0002." in references
    cited = {"paper-a", "paper-b"}
    counts = reconcile(store, cited)
    assert counts.balances
    assert counts.retrieved == counts.cited + counts.excluded


def test_excluded_source_carries_a_doi_or_url() -> None:
    store = _store()
    text = _render(store, _draft(), critic_accepted=True)
    left = next(line for line in text.splitlines() if line.startswith("- left |"))
    assert "OFF_TOPIC" in left
    assert "[doi:10.18653/v1/2024.emnlp-main.483](https://doi.org/10.18653/v1/2024.emnlp-main.483)" in left
    assert (
        '- bare | "A note with no DOI" | corroborative | BELOW_CUTOFF | '
        "[link](https://example.test/bare)"
    ) in text


def test_key_defines_tiers_grades_and_the_policy_version() -> None:
    text = _render(_store(), _draft(), critic_accepted=True)
    key, _, _ = text.partition("## Findings")
    for label in ("T1", "T2", "T3", "High", "Medium", "Low", "Low-Med"):
        assert f"**{label}.**" in key
    assert "Graded under policy schema version 1." in key
    assert "docs/design.md" in key
    assert "docs/runbook.md" in key
    assert "Grade: Low-Med" not in key


def test_claim_heading_uses_the_governed_text() -> None:
    text = _render(_store(), _draft(), critic_accepted=True)
    assert "### A synthetic practice improves recall." in text
    assert f"Claim id: `{CLAIM_ID}`" in text
    assert f"### {CLAIM_ID}" not in text


def test_flagged_release_lists_claims_instead_of_findings_none() -> None:
    store = _store()
    released = _render(store, _draft(), critic_accepted=False)
    assert "## Findings\n\nNone." not in released
    findings, _, flagged = released.partition("## Flagged claims")
    assert "labelled as flagged" in findings
    assert "### A synthetic practice improves recall." in findings
    assert "Flagged: yes" in findings
    assert "They are not official findings." in findings
    official = _render(store, _low_draft(), critic_accepted=True)
    assert "## Findings\n\nNone." in official
    low_findings, _, _ = official.partition("## Flagged claims")
    assert "Grade: Low" not in low_findings
    assert "Grade: Low" in official


def test_human_decisions_include_the_reason() -> None:
    text = _render(_store(), _draft(), critic_accepted=True)
    assert "## Decisions" in text
    assert "Release the draft because the excerpts still support it (claim claim-1)" in text


def test_critic_reasons_render_when_present_and_degrade_when_absent() -> None:
    store = _store()
    present = _render(store, _draft(), critic_accepted=False, critic_reasons=("The support is still thin.",))
    assert '"The support is still thin."' in present
    absent = _render(store, _draft(), critic_accepted=False)
    assert "Critic reasons: not recorded." in absent
    assert "The support is still thin." not in absent
    accepted = _render(store, _draft(), critic_accepted=True)
    assert "Critic reasons" not in accepted
    assert critic_reasons_from_state({}) is None
    assert critic_reasons_from_state({"critic_reasons": ["Thin support."]}) == ("Thin support.",)
    nested = critic_reasons_from_state(
        {"critic_review": {"note": "Too broad.", "reasons": ["Period mismatch."]}}
    )
    assert nested == ("Period mismatch.", "Too broad.")
    assert critic_reasons_from_state({"draft_review": {"note": ""}}) == ()
    assert critic_reasons_from_state({"unrelated": "ignore me"}) is None


def test_skipped_retrieval_and_off_topic_exclusion_stay_in_the_report() -> None:
    store = _store()
    skipped = {"openalex\tsynthetic recall practice": "adapter not configured"}
    text = _render(store, _draft(), critic_accepted=False, skipped_queries=skipped)
    assert (
        'The openalex search "synthetic recall practice" was skipped (adapter not configured). '
        "It is not counted as completed."
    ) in text
    left = next(line for line in text.splitlines() if line.startswith("- left |"))
    assert "OFF_TOPIC" in left
    assert "https://doi.org/10.18653/v1/2024.emnlp-main.483" in left
    view = build_report_view(
        question=QUESTION,
        plan_version=1,
        plan_hash="abc",
        draft=_draft(),
        store=store,
        policy=load_policy(),
        run_id=run_identifier(QUESTION),
        critic_accepted=False,
        llm_mode="mock",
        skipped_queries=skipped,
    )
    page = render_html(view, run_label="sample")
    assert "was skipped (adapter not configured)" in page
    assert "OFF_TOPIC" in page
    assert "https://doi.org/10.18653/v1/2024.emnlp-main.483" in page
    store.close()


def test_html_report_is_self_contained_and_escapes_text() -> None:
    store = _store()
    view = build_report_view(
        question=QUESTION,
        plan_version=1,
        plan_hash="abc",
        draft=_draft(),
        store=store,
        policy=load_policy(),
        run_id=run_identifier(QUESTION),
        critic_accepted=False,
        llm_mode="mock",
        critic_reasons=None,
    )
    page = render_html(view, run_label="fixture", cost_usd=1.81, active_seconds=1153)
    assert page.startswith("<!DOCTYPE html>")
    assert '<html lang="en" data-theme="dark">' in page
    assert "@media print" in page
    assert "@media (max-width: 900px)" in page
    assert 'id="ref-table"' in page
    assert 'id="excl-search"' in page
    assert 'id="filter-tier"' in page
    assert 'id="filter-claim"' in page
    assert "Spend $1.81" in page
    assert "19 min 13 sec" in page
    assert "Released with flags" in page
    _assert_self_contained(page)
    _assert_branded_key_table(page)
    assert "<script>alert" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "https://doi.org/10.1145/3449287" in page
    assert "https://openreview.net/forum?id=abc" in page
    assert "split(/\\s+/)" in page
    store.close()


def test_cli_html_writes_a_file_for_the_fixture_run(tmp_path: Path, capsys) -> None:
    run_dir = _run_example(tmp_path)
    before = (run_dir / "report.md").read_text(encoding="utf-8")
    capsys.readouterr()
    assert main(["report", "--run-dir", str(run_dir), "--html"]) == 0
    html_path = run_dir / "report.html"
    page = html_path.read_text(encoding="utf-8")
    assert page.startswith("<!DOCTYPE html>")
    assert "Does a synthetic practice improve recall?" in page
    assert 'href="https://synthetic.example/s1"' in page
    _assert_self_contained(page)
    _assert_branded_key_table(page)
    markdown = (run_dir / "report.md").read_text(encoding="utf-8")
    assert markdown == before
    assert "## References" in markdown
    assert "## How to read this report" in markdown
    assert "Synthetic, 2024" in markdown
    assert "[link](https://synthetic.example/s1)" in markdown
    captured = capsys.readouterr()
    assert captured.out.startswith("<!DOCTYPE html>")



def test_key_table_rows_keep_the_prose_wording() -> None:
    derived = {
        term: f"{meaning} {use}"
        for _group, rows in KEY_TABLE_GROUPS
        for term, meaning, use in rows
    }
    assert derived == dict(TIER_GRADE_KEY)


def _assert_self_contained(page: str) -> None:
    assert "<link" not in page
    assert "@import" not in page
    assert "url(http" not in page
    assert "javascript:" not in page
    for token in ("src=", "srcset="):
        for chunk in page.split(token)[1:]:
            value = chunk.lstrip()
            assert value.startswith('"data:image/png;base64,'), value[:120]


def _assert_branded_key_table(page: str) -> None:
    assert 'alt="KRIOS: Knowledge &amp; Research Intelligence Orchestration System"' in page
    assert 'alt="Shuriken"' in page
    assert "krios-banner" in page
    assert "shuriken-badge" in page
    assert "brand-dark" in page
    assert "brand-light" in page
    assert 'class="key-table"' in page
    assert ">Term<" in page
    assert ">Meaning<" in page
    assert ">How to use it<" in page
    assert ">Source tiers<" in page
    assert ">Claim grades<" in page
    for term in ("T1", "T2", "T3", "High", "Medium", "Low", "Low-Med"):
        assert f">{term}<" in page
    assert "It can support a finding when it is credible and independent." in page
    assert "A High claim can carry a finding." in page
    assert "Governed. Evidence-driven. Human-led." in page
    assert "An evidence-governed multi-agent research system" in page
    assert page.count("data:image/png;base64,") >= 4


def _render(
    store: EvidenceStore,
    draft: SynthesisDraft,
    *,
    critic_accepted: bool,
    critic_reasons: tuple[str, ...] | None = None,
    skipped_queries: dict[str, str] | None = None,
) -> str:
    return render_report(
        question=QUESTION,
        plan_version=1,
        plan_hash="abc",
        draft=draft,
        store=store,
        policy=load_policy(),
        run_id=run_identifier(QUESTION),
        critic_accepted=critic_accepted,
        llm_mode="mock",
        critic_reasons=critic_reasons,
        skipped_queries=skipped_queries,
    )


def _draft() -> SynthesisDraft:
    return SynthesisDraft.model_validate(
        {
            "draft_id": "draft-0",
            "sentences": [
                {
                    "text": "The synthetic studies support a higher recall after the practice.",
                    "claim_id": CLAIM_ID,
                    "grade": "High",
                    "contested": False,
                    "carries_finding": True,
                    "hedged": False,
                    "citations": [
                        {"evidence_id": "id-0001", "locator": "p. 1"},
                        {"evidence_id": "id-0002", "locator": "Abstract"},
                    ],
                },
                {
                    "text": "A second sentence cites the same study.",
                    "claim_id": CLAIM_ID,
                    "grade": "High",
                    "contested": False,
                    "carries_finding": True,
                    "hedged": False,
                    "citations": [{"evidence_id": "id-0003", "locator": "p. 4"}],
                },
            ],
            "contested": [],
            "limitations": ["The sources are synthetic."],
        }
    )


def _low_draft() -> SynthesisDraft:
    return SynthesisDraft.model_validate(
        {
            "draft_id": "draft-low",
            "sentences": [
                {
                    "text": "The synthetic report may describe a recall change, and the claim is flagged.",
                    "claim_id": CLAIM_ID,
                    "grade": "Low",
                    "contested": False,
                    "carries_finding": False,
                    "hedged": True,
                    "citations": [{"evidence_id": "id-0001", "locator": "p. 1"}],
                }
            ],
            "contested": [],
            "limitations": ["The sources are synthetic."],
        }
    )


def _store() -> EvidenceStore:
    store = EvidenceStore()
    store.add_claim(Claim(text=CLAIM, id=CLAIM_ID, grade="High", carries_finding=True))
    store.add_source(
        Source(
            id="paper-a",
            url="https://doi.org/10.1145/3449287",
            title="To Trust or to Think: Cognitive forcing",
            author="Zana Buçinca; Maja Barbara Malaya",
            published_at="2021-04-01",
            venue="Proceedings of the ACM on Human-Computer Interaction",
            tier="T2",
            doi="10.1145/3449287",
        )
    )
    store.add_source(
        Source(
            id="paper-b",
            url="https://openreview.net/forum?id=abc",
            title="Mind the Confidence Gap: Overconfidence in models",
            author="Prateek Chhikara",
            published_at="2025-02-01",
            venue="Transactions on machine learning research",
            tier="T3",
            doi="10.48550/arxiv.2502.11028",
        )
    )
    store.add_source(
        Source(
            id="left",
            url="javascript:alert(1)",
            title='Perceptions of linguistic uncertainty"><script>alert(1)</script>',
            tier="T2",
            doi="10.18653/v1/2024.emnlp-main.483",
            status="excluded",
        )
    )
    store.add_source(
        Source(
            id="bare",
            url="https://example.test/bare",
            title="A note with no DOI",
            tier="T3",
            status="corroborative",
        )
    )
    for evidence_id, source_id, locator in (
        ("id-0001", "paper-a", "p. 1"),
        ("id-0002", "paper-b", "Abstract"),
        ("id-0003", "paper-a", "p. 4"),
    ):
        store.add_evidence(
            EvidenceRecord(
                source_id,
                CLAIM_ID,
                "The synthetic result held.",
                locator,
                Stance.SUPPORTS,
                0.9,
                id=evidence_id,
            )
        )
    for source_id, code, status in (
        ("left", "OFF_TOPIC", "excluded"),
        ("bare", "BELOW_CUTOFF", "corroborative"),
    ):
        store.add_status_change(
            StatusChange(
                reason_code=code,
                made_by="code",
                new_status=status,
                previous_status="admitted",
                source_id=source_id,
            )
        )
    store.add_decision(
        Decision(
            description="Release the draft because the excerpts still support it",
            made_by="human",
            rationale="Release the draft because the excerpts still support it",
            claim_id=CLAIM_ID,
        )
    )
    return store


def _fixture_view():
    store = _store()
    view = build_report_view(
        question=QUESTION,
        plan_version=1,
        plan_hash="abc",
        draft=_draft(),
        store=store,
        policy=load_policy(),
        run_id=run_identifier(QUESTION),
        critic_accepted=False,
        llm_mode="mock",
    )
    return store, view


def _css(page: str) -> str:
    return page.split("<style>", 1)[1].split("</style>", 1)[0]


def _hex_to_rgb(value: str) -> tuple[float, float, float]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def _luminance(value: str) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in _hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _root_vars(css: str, selector: str) -> dict[str, str]:
    import re

    block = css.split(selector + " {", 1)[1].split("}", 1)[0]
    return dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", block))


def test_html_is_dark_by_default_with_light_toggle() -> None:
    from krios.shuriken.report_html import render_html

    store, view = _fixture_view()
    page = render_html(view, run_label="fixture")
    css = _css(page)
    root = _root_vars(css, ":root")
    assert root["--bg"] == "#101716"
    assert _luminance(root["--bg"]) < 0.05
    assert "color-scheme: dark" in css
    # No OS-preference switch: dark does not depend on the viewer's setting.
    assert "prefers-color-scheme" not in css
    assert 'class="theme-toggle"' in page
    assert 'data-theme", light ? "light" : "dark"' in page
    # Light stays available through the toggle, with the original palette.
    assert _root_vars(css, ':root[data-theme="light"]')["--bg"] == "#f6f4ef"
    store.close()


def test_html_dark_palette_has_readable_contrast() -> None:
    from krios.shuriken.report_html import render_html

    store, view = _fixture_view()
    css = _css(render_html(view, run_label="fixture"))
    store.close()
    root = _root_vars(css, ":root")
    for fg, bg in (
        ("--text", "--bg"),
        ("--text", "--card"),
        ("--muted", "--bg"),
        ("--muted", "--card"),
        ("--teal-dark", "--bg"),
        ("--high", "--high-bg"),
        ("--medium", "--medium-bg"),
        ("--low", "--low-bg"),
        ("--flag", "--flag-bg"),
        ("--ok", "--ok-bg"),
        ("--t1", "--t1-bg"),
        ("--t2", "--t2-bg"),
        ("--t3", "--t3-bg"),
    ):
        assert _contrast(root[fg], root[bg]) >= 4.5, (fg, bg)


def test_html_brand_images_have_dark_default_and_light_variant() -> None:
    from krios.shuriken.report_html import _brand_data_uris, render_html

    uris = _brand_data_uris()
    store, view = _fixture_view()
    page = render_html(view, run_label="fixture")
    store.close()
    css = _css(page)
    assert uris["krios-banner-dark.png"] in page
    assert uris["krios-banner-light.png"] in page
    assert uris["shuriken-badge-dark.png"] in page
    assert uris["shuriken-badge-light.png"] in page
    assert ":root .brand-light { display: none; }" in css
    # Print forces the light palette and light artwork on white paper.
    printed = css.split("@media print", 1)[1]
    assert "--bg: #f6f4ef" in printed
    assert ".brand-light { display: block !important; }" in printed
    assert ".theme-toggle" in printed
