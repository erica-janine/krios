"""Self-contained HTML report.

Built from the structured report view, not from Markdown. CSS, script, and the
KRIOS and Shuriken brand images from assets/brand/ are inlined (the images as
base64 data URIs). Source titles, excerpts, notes, and URLs are escaped. A
work URL is linked only when it is http or https.
"""

from __future__ import annotations

import base64
import html
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from krios.shuriken.report_view import (
    Biblio,
    CitationView,
    ClaimView,
    ExcludedView,
    FLAGGED_SECTION_POINTER,
    KEY_TABLE_GROUPS,
    ReferenceView,
    ReportView,
)

HTML_FILENAME = "report.html"

_CSS = """
:root {
  color-scheme: dark;
  --teal: #6fc4b3;
  --teal-dark: #9ad9cc;
  --teal-mid: #5fb3a3;
  --teal-soft: #1a2c28;
  --bg: #101716;
  --card: #18211f;
  --text: #e8eeeb;
  --muted: #9aa8a4;
  --line: #2c3b37;
  --high: #7fd0a6;
  --high-bg: #163427;
  --medium: #8bb4e8;
  --medium-bg: #1a2838;
  --low: #f0b27a;
  --low-bg: #3a2a16;
  --flag: #f0a090;
  --flag-bg: #3a1f1a;
  --ok: #6fc4b3;
  --ok-bg: #1a2c28;
  --t1: #8bb4e8;
  --t1-bg: #1a2838;
  --t2: #6fc4b3;
  --t2-bg: #1a2c28;
  --t3: #e0c888;
  --t3-bg: #2f2918;
  --shadow: 0 1px 2px rgba(0,0,0,.3), 0 8px 24px rgba(0,0,0,.25);
  --radius: 14px;
  --sidebar: 250px;
  --sans: "Segoe UI", system-ui, -apple-system, Roboto, Helvetica, Arial, sans-serif;
  --mono: ui-monospace, "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
}
:root[data-theme="light"] {
  color-scheme: light;
@@LIGHT@@
}
/* Brand images are display:block; hide the light variant by default. */
:root .brand-light { display: none; }
:root[data-theme="light"] .brand-light { display: block; }
:root[data-theme="light"] .brand-dark { display: none; }
.theme-toggle {
  display: inline-block; margin: 0 0 .8rem; padding: .3rem .7rem; cursor: pointer;
  background: var(--card); color: var(--text); border: 1px solid var(--line);
  border-radius: 8px; font: inherit; font-size: .85rem;
}
.theme-toggle:hover, .theme-toggle:focus { background: var(--teal-soft); }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: var(--sans);
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  font-size: 16.5px;
}
a { color: var(--teal-dark); }
a:hover { text-decoration-thickness: 2px; }
.skip {
  position: absolute; left: -999px; top: 0;
  background: var(--card); color: var(--text); padding: .5rem 1rem; z-index: 20;
}
.skip:focus { left: 1rem; top: 1rem; }
.page {
  display: grid;
  grid-template-columns: var(--sidebar) minmax(0, 1fr);
  max-width: 1280px;
  margin: 0 auto;
}
.toc {
  position: sticky; top: 0; align-self: start; height: 100vh; overflow: auto;
  padding: 1.5rem 1.1rem 2rem 1.4rem;
  border-right: 1px solid var(--line);
  background: var(--bg);
}
.toc h2 {
  font-size: .72rem; letter-spacing: .12em; text-transform: uppercase;
  color: var(--muted); margin: 0 0 .8rem; border: 0;
}
.toc ol { list-style: none; margin: 0; padding: 0; }
.toc a {
  display: block; text-decoration: none; color: var(--text);
  padding: .35rem .5rem; border-radius: 8px; font-size: .92rem;
}
.toc a:hover, .toc a:focus { background: var(--teal-soft); }
.main { padding: 1.5rem 1.75rem 4rem; min-width: 0; }
.brand-banner { text-align: center; margin: 0 0 .35rem; }
.krios-banner { display: block; width: min(800px, 100%); height: auto; margin: 0 auto; }
.tagline {
  text-align: center; font-style: italic; color: var(--muted);
  margin: .15rem 0 1.1rem; font-size: 1.02rem;
}
.brand-lockup {
  display: flex; flex-wrap: wrap; align-items: center; gap: .75rem 1rem;
  margin: 0 0 .85rem;
}
.shuriken-badge { display: block; width: 72px; height: auto; }
.toc-brand { margin: 0 0 1rem; }
.toc-brand .shuriken-badge { width: 52px; }
.brand { display: flex; flex-direction: column; gap: .15rem; min-width: 0; }
.brand .mark {
  font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
  font-size: .82rem; color: var(--teal);
}
.brand .tag { color: var(--muted); font-size: .9rem; }
header.report-header h1 {
  font-size: 1.85rem; line-height: 1.25; margin: .2rem 0 .8rem;
  font-weight: 650; color: var(--teal-dark);
}
.meta-row {
  display: flex; flex-wrap: wrap; gap: .5rem .75rem; align-items: center;
  margin-bottom: 1.2rem; color: var(--muted); font-size: .92rem;
}
.badge {
  display: inline-flex; align-items: center; gap: .35rem;
  background: var(--flag-bg); color: var(--flag); border: 1px solid var(--flag);
  border-radius: 999px; padding: .15rem .7rem; font-weight: 600; font-size: .82rem;
}
.badge-ok { background: var(--ok-bg); color: var(--ok); border-color: var(--ok); }
.badge-muted { background: var(--teal-soft); color: var(--muted); border-color: var(--line); }
.summary {
  background: var(--card); border: 1px solid var(--line); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: 1.15rem 1.25rem 1.25rem; margin: 0 0 2rem;
}
.summary h2 { margin: 0 0 .8rem; font-size: 1.05rem; color: var(--teal-dark); border: 0; }
.stats {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .75rem 1rem;
}
.stat { background: var(--teal-soft); border-radius: 10px; padding: .7rem .85rem; }
.stat .k {
  display: block; font-size: .72rem; text-transform: uppercase;
  letter-spacing: .08em; color: var(--muted);
}
.stat .v { display: block; font-weight: 650; margin-top: .15rem; }
.summary .chips, .chips { margin: .9rem 0 .3rem; display: flex; flex-wrap: wrap; gap: .4rem; }
.summary .decision, .summary .critic { margin: .7rem 0 0; color: var(--text); font-size: .95rem; }
.summary .decision strong, .summary .critic strong { color: var(--teal-dark); }
h2 {
  margin: 2.2rem 0 .8rem; color: var(--teal-dark); font-size: 1.35rem;
  border-bottom: 2px solid var(--teal); padding-bottom: .3rem;
}
h3 { margin: 0 0 .4rem; font-size: 1.12rem; line-height: 1.4; }
h4 {
  margin: 0 0 .35rem; font-size: .92rem; color: var(--muted); font-weight: 650;
  letter-spacing: .02em; text-transform: uppercase;
}
.claim-card {
  background: var(--card); border: 1px solid var(--line); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: 1.2rem 1.25rem 1rem; margin: 1rem 0 1.4rem;
}
.claim-id { margin: .35rem 0 .5rem; color: var(--muted); font-size: .85rem; }
.id-label { font-weight: 600; }
code, .ev-id {
  font-family: var(--mono); font-size: .84em; background: var(--teal-soft);
  padding: .05em .35em; border-radius: 5px; word-break: break-all;
}
.chip {
  display: inline-flex; align-items: center; border-radius: 999px;
  padding: .08rem .55rem; font-size: .78rem; font-weight: 650; border: 1px solid transparent;
}
.chip-high { background: var(--high-bg); color: var(--high); }
.chip-medium { background: var(--medium-bg); color: var(--medium); }
.chip-low, .chip-lowmed { background: var(--low-bg); color: var(--low); }
.chip-flag { background: var(--flag-bg); color: var(--flag); }
.chip-ok { background: var(--ok-bg); color: var(--ok); }
.chip-unset { background: var(--teal-soft); color: var(--muted); }
.chip-tier-t1 { background: var(--t1-bg); color: var(--t1); }
.chip-tier-t2 { background: var(--t2-bg); color: var(--t2); }
.chip-tier-t3 { background: var(--t3-bg); color: var(--t3); }
.finding { margin: 1rem 0 1.1rem; padding-top: .4rem; border-top: 1px solid var(--line); }
.finding-text { margin: 0 0 .7rem; }
.citation {
  margin: .6rem 0; padding: .7rem .85rem; background: var(--teal-soft); border-radius: 10px;
}
.citation-meta { display: flex; flex-wrap: wrap; gap: .35rem .6rem; align-items: center; margin-bottom: .3rem; }
.citation-meta .ev-id { text-decoration: none; color: var(--teal-dark); }
.locator { color: var(--muted); font-size: .88rem; }
.citation-biblio { margin: 0 0 .45rem; }
.citation-biblio a { font-weight: 600; text-decoration: none; }
.citation-biblio a:hover { text-decoration: underline; }
.doi-line { display: block; font-weight: 400; font-size: .9rem; color: var(--muted); }
blockquote {
  margin: 0; padding: .55rem .8rem; border-left: 3px solid var(--teal);
  background: var(--card); border-radius: 0 8px 8px 0; color: var(--text);
}
blockquote p { margin: 0; }
.toolbar { display: flex; flex-wrap: wrap; gap: .6rem .8rem; align-items: center; margin: 0 0 .8rem; }
.toolbar label { font-size: .88rem; color: var(--muted); }
.toolbar select, .toolbar input[type="search"] {
  font: inherit; font-size: .92rem; padding: .3rem .5rem;
  border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--text);
}
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--card); }
table { border-collapse: collapse; width: 100%; font-size: .9rem; }
th, td { text-align: left; padding: .5rem .65rem; vertical-align: top; border-bottom: 1px solid var(--line); }
th {
  font-size: .75rem; letter-spacing: .04em; text-transform: uppercase; color: var(--muted);
  background: var(--teal-soft); position: sticky; top: 0; cursor: pointer;
  white-space: nowrap; user-select: none;
}
th.nosort { cursor: default; }
th[aria-sort="asc"]::after { content: " \\25B2"; font-size: .7em; }
th[aria-sort="desc"]::after { content: " \\25BC"; font-size: .7em; }
tr:hover td { background: var(--teal-soft); }
details.block {
  background: var(--card); border: 1px solid var(--line); border-radius: var(--radius);
  padding: .4rem 1rem 1rem; margin: 1rem 0;
}
details.block > summary {
  cursor: pointer; font-weight: 650; color: var(--teal-dark); padding: .7rem 0; list-style: none;
}
details.block > summary::-webkit-details-marker { display: none; }
details.block > summary::before { content: "\\25B8 "; }
details.block[open] > summary::before { content: "\\25BE "; }
.note { color: var(--muted); font-size: .92rem; }
ul.plain { padding-left: 1.2rem; }
li { margin: .25rem 0; }
.key-list { padding-left: 1.2rem; }
.key-list li { margin: .35rem 0; }
.key-table-wrap { margin: .6rem 0 0; }
table.key-table { font-size: .95rem; }
table.key-table th.nosort { cursor: default; }
table.key-table .term { font-weight: 700; white-space: nowrap; color: var(--teal-dark); }
table.key-table .group th {
  background: var(--card); color: var(--teal-dark); cursor: default;
  text-transform: none; letter-spacing: 0; font-size: .95rem;
  border-bottom: 2px solid var(--teal); padding-top: .85rem;
}
footer.site {
  margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--line);
  color: var(--muted); font-size: .85rem;
}
.toc .toc-toggle {
  display: none; font: inherit; background: var(--card); color: var(--text);
  border: 1px solid var(--line); border-radius: 8px; padding: .25rem .6rem;
  margin-left: .5rem; cursor: pointer;
}
@media (max-width: 900px) {
  .page { display: block; }
  .toc {
    position: sticky; top: 0; height: auto; z-index: 5;
    border-right: 0; border-bottom: 1px solid var(--line); padding: .6rem 1rem;
  }
  .toc h2 { display: inline; }
  .toc ol { display: none; }
  .toc.expanded ol { display: block; }
  .toc .toc-toggle { display: inline-block; }
  .main { padding: 1rem 1rem 3rem; }
  header.report-header h1 { font-size: 1.45rem; }
  .shuriken-badge { width: 56px; }
}
@media print {
  :root[data-theme] {
@@LIGHT@@
  }
  body { background: #fff; color: #111; font-size: 11pt; }
  a { color: #1e4a42; }
  .toc, .toc-toggle, .toolbar, .skip, details.block > summary { display: none !important; }
  .page { display: block; max-width: none; }
  .main { padding: 0; }
  .summary, .claim-card, details.block, .table-wrap, .citation { box-shadow: none; break-inside: avoid; }
  details.block { display: block; border: 0; padding: 0; background: transparent; }
  details.block > *:not(summary) { display: block !important; }
  a[href^="http"]::after { content: " (" attr(href) ")"; font-size: .8em; color: #444; font-weight: 400; }
  .krios-banner { width: 100%; max-width: 800px; }
  .toc-brand, .theme-toggle { display: none !important; }
  .brand-dark { display: none !important; }
  .brand-light { display: block !important; }
  .badge, .chip { border: 1px solid #333; }
  h2 { break-after: avoid; }
}
"""

_LIGHT_VARS = """
  --teal: #2f6f62;
  --teal-dark: #1e4a42;
  --teal-mid: #3d8b7a;
  --teal-soft: #e7f3ef;
  --bg: #f6f4ef;
  --card: #ffffff;
  --text: #1c2422;
  --muted: #5a6a66;
  --line: #d7dfdb;
  --high: #1b6b45;
  --high-bg: #e3f6eb;
  --medium: #1b4f8a;
  --medium-bg: #e4eef8;
  --low: #8a4b10;
  --low-bg: #fdecd8;
  --flag: #8b3a2c;
  --flag-bg: #fde7e2;
  --ok: #2f6f62;
  --ok-bg: #e7f3ef;
  --t1: #1b4f8a;
  --t1-bg: #e4eef8;
  --t2: #2f6f62;
  --t2-bg: #e7f3ef;
  --t3: #6d5720;
  --t3-bg: #f5edd8;
  --shadow: 0 1px 2px rgba(30,74,66,.06), 0 8px 24px rgba(30,74,66,.06);
"""
_CSS = _CSS.replace("@@LIGHT@@", _LIGHT_VARS.strip("\n"))

_JS = """
(function () {
  var root = document.documentElement;
  var themeBtn = document.querySelector(".theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var light = root.getAttribute("data-theme") !== "light";
      root.setAttribute("data-theme", light ? "light" : "dark");
      themeBtn.setAttribute("aria-pressed", light ? "true" : "false");
      themeBtn.textContent = light ? "Switch to dark" : "Switch to light";
    });
  }
  var toc = document.querySelector(".toc");
  var toggle = document.querySelector(".toc-toggle");
  if (toggle && toc) {
    toggle.addEventListener("click", function () {
      var open = toc.classList.toggle("expanded");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Hide" : "Show";
    });
  }

  function setupTable(tableId) {
    var table = document.getElementById(tableId);
    if (!table || !table.tHead || !table.tBodies.length) return;
    var tbody = table.tBodies[0];
    var headers = table.tHead.querySelectorAll("th");
    headers.forEach(function (th, idx) {
      if (th.classList.contains("nosort")) return;
      th.tabIndex = 0;
      th.addEventListener("click", function () { sortBy(idx, th); });
      th.addEventListener("keydown", function (ev) {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); sortBy(idx, th); }
      });
    });
    function sortBy(idx, th) {
      var rows = Array.prototype.slice.call(tbody.rows);
      var dir = th.getAttribute("aria-sort") === "asc" ? "desc" : "asc";
      headers.forEach(function (header) { header.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
      rows.sort(function (a, b) {
        var av = cellValue(a, idx);
        var bv = cellValue(b, idx);
        if (av < bv) return dir === "asc" ? -1 : 1;
        if (av > bv) return dir === "asc" ? 1 : -1;
        return 0;
      });
      rows.forEach(function (row) { tbody.appendChild(row); });
    }
    function cellValue(row, idx) {
      var cell = row.cells[idx];
      if (!cell) return "";
      return (cell.getAttribute("data-sort") || cell.textContent || "").trim().toLowerCase();
    }
  }

  function applyRefFilters() {
    var tierEl = document.getElementById("filter-tier");
    var claimEl = document.getElementById("filter-claim");
    var tier = tierEl ? tierEl.value : "all";
    var claim = claimEl ? claimEl.value : "all";
    document.querySelectorAll("#ref-table tbody tr").forEach(function (row) {
      var okTier = tier === "all" || row.getAttribute("data-tier") === tier;
      var claims = (row.getAttribute("data-claims") || "").split(/\\s+/);
      var okClaim = claim === "all" || claims.indexOf(claim) !== -1;
      row.style.display = (okTier && okClaim) ? "" : "none";
    });
  }
  var filterTier = document.getElementById("filter-tier");
  var filterClaim = document.getElementById("filter-claim");
  if (filterTier) filterTier.addEventListener("change", applyRefFilters);
  if (filterClaim) filterClaim.addEventListener("change", applyRefFilters);
  setupTable("ref-table");

  function applyExclFilters() {
    var search = document.getElementById("excl-search");
    var status = document.getElementById("excl-status");
    var reason = document.getElementById("excl-reason");
    var query = (search && search.value || "").toLowerCase();
    var statusValue = status ? status.value : "all";
    var reasonValue = reason ? reason.value : "all";
    document.querySelectorAll("#excl-table tbody tr").forEach(function (row) {
      var text = row.textContent.toLowerCase();
      var okQuery = !query || text.indexOf(query) !== -1;
      var okStatus = statusValue === "all" || row.getAttribute("data-status") === statusValue;
      var okReason = reasonValue === "all" || row.getAttribute("data-reason") === reasonValue;
      row.style.display = (okQuery && okStatus && okReason) ? "" : "none";
    });
  }
  ["excl-search", "excl-status", "excl-reason"].forEach(function (id) {
    var el = document.getElementById(id);
    if (!el) return;
    el.addEventListener(id === "excl-search" ? "input" : "change", applyExclFilters);
  });
  setupTable("excl-table");

  window.addEventListener("beforeprint", function () {
    document.querySelectorAll("details").forEach(function (item) { item.setAttribute("open", ""); });
  });
})();
"""


def render_html(
    view: ReportView,
    *,
    run_label: str = "",
    cost_usd: float | None = None,
    active_seconds: float | None = None,
) -> str:
    """One HTML document. No network, no external file."""
    title = "KRIOS Shuriken report"
    if run_label:
        title = f"{title} — {run_label}"
    description = " ".join(view.question.split())
    if len(description) > 180:
        description = description[:177].rstrip() + "..."
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en" data-theme="dark">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(title)}</title>",
        f'<meta name="description" content="{_esc(description)}">',
        "<style>",
        _CSS,
        "</style>",
        "</head>",
        "<body>",
        '<a class="skip" href="#main">Skip to content</a>',
        '<div class="page">',
        _toc(),
        '<div class="main" id="main">',
        _header(view, run_label=run_label, cost_usd=cost_usd, active_seconds=active_seconds),
        _summary(view),
        _key(view),
        _plan(view),
        _findings(view),
        _flagged(view),
        _contested(view),
        _decisions(view),
        _limitations(view),
        _references(view),
        _excluded(view),
        _reproducibility(view),
        _footer(run_label),
        "</div>",
        "</div>",
        "<script>",
        _JS,
        "</script>",
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(parts)


_BRAND_FILES = (
    "krios-banner-light.png",
    "krios-banner-dark.png",
    "shuriken-badge-light.png",
    "shuriken-badge-dark.png",
)


def _brand_dir() -> Path | None:
    """Return the repo assets/brand directory when this checkout has it."""
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "assets" / "brand"
        if candidate.is_dir():
            return candidate
    return None


@lru_cache(maxsize=1)
def _brand_data_uris() -> dict[str, str]:
    """Map brand filenames to data URIs. Missing files are omitted."""
    folder = _brand_dir()
    if folder is None:
        return {}
    uris: dict[str, str] = {}
    for name in _BRAND_FILES:
        path = folder / name
        if not path.is_file():
            continue
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        uris[name] = f"data:image/png;base64,{payload}"
    return uris


def _brand_picture(
    *,
    light: str,
    dark: str,
    alt: str,
    css_class: str,
    width: int,
) -> str:
    """Dark (default) and light brand images, same assets as the README, or empty."""
    uris = _brand_data_uris()
    if light not in uris or dark not in uris:
        return ""
    return (
        f'<img class="{_esc(css_class)} brand-dark" src="{uris[dark]}" width="{width}" '
        f'alt="{_esc(alt)}">'
        f'<img class="{_esc(css_class)} brand-light" src="{uris[light]}" width="{width}" '
        f'alt="{_esc(alt)}">'
    )


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _toc() -> str:
    items = (
        ("question", "Question"),
        ("summary", "Summary"),
        ("key", "How to read this report"),
        ("plan", "Approved plan"),
        ("findings", "Findings"),
        ("flagged-claims", "Flagged claims"),
        ("contested", "Contested claims"),
        ("decisions", "Decisions"),
        ("limitations", "Limitations"),
        ("references", "References"),
        ("excluded", "Excluded sources"),
        ("reproducibility", "Reproducibility"),
    )
    links = "".join(f'<li><a href="#{anchor}">{_esc(label)}</a></li>' for anchor, label in items)
    badge = _brand_picture(
        light="shuriken-badge-light.png",
        dark="shuriken-badge-dark.png",
        alt="Shuriken",
        css_class="shuriken-badge",
        width=52,
    )
    brand = f'<div class="toc-brand">{badge}</div>' if badge else ""
    return (
        '<nav class="toc" aria-label="Table of contents">'
        f"{brand}"
        '<button type="button" class="theme-toggle" aria-pressed="false">Switch to light</button>'
        "<h2>Contents</h2>"
        '<button type="button" class="toc-toggle" aria-expanded="false">Show</button>'
        f"<ol>{links}</ol></nav>"
    )


def _header(
    view: ReportView,
    *,
    run_label: str,
    cost_usd: float | None,
    active_seconds: float | None,
) -> str:
    bits = [f'<span class="badge {_badge_class(view)}">{_esc(_badge_text(view))}</span>']
    when = _format_when(view.reported_at)
    if when:
        bits.append(f"<span>{_esc(when)}</span>")
    if cost_usd is not None:
        bits.append(f"<span>Spend ${cost_usd:,.2f}</span>")
    if active_seconds is not None:
        bits.append(f"<span>Duration {_esc(_format_duration(active_seconds))}</span>")
    if run_label:
        bits.append(f"<span>Run {_esc(run_label)}</span>")
    banner = _brand_picture(
        light="krios-banner-light.png",
        dark="krios-banner-dark.png",
        alt="KRIOS: Knowledge & Research Intelligence Orchestration System",
        css_class="krios-banner",
        width=800,
    )
    badge = _brand_picture(
        light="shuriken-badge-light.png",
        dark="shuriken-badge-dark.png",
        alt="Shuriken",
        css_class="shuriken-badge",
        width=110,
    )
    banner_block = f'<div class="brand-banner">{banner}</div>' if banner else ""
    tagline = '<p class="tagline">Governed. Evidence-driven. Human-led.</p>'
    lockup = (
        f'<div class="brand-lockup">{badge}'
        '<div class="brand"><span class="mark">KRIOS Shuriken</span>'
        '<span class="tag">An evidence-governed multi-agent research system</span>'
        "</div></div>"
    )
    return (
        '<header class="report-header">'
        f"{banner_block}{tagline}{lockup}"
        f'<h1 id="question">{_esc(view.question)}</h1>'
        f'<div class="meta-row">{"".join(bits)}</div></header>'
    )


def _summary(view: ReportView) -> str:
    official = "None" if view.official_finding_count == 0 else str(view.official_finding_count)
    critic = "Accepted" if view.critic_accepted else "Declined"
    stats = (
        ("Sources retrieved", str(view.counts.retrieved)),
        ("Sources cited", str(view.counts.cited)),
        ("Evidence records cited", str(view.evidence_cited)),
        ("Excluded or de-prioritized", str(view.counts.excluded)),
        ("Official findings", official),
        ("Critic outcome", critic),
    )
    cards = "".join(
        f'<div class="stat"><span class="k">{_esc(label)}</span><span class="v">{_esc(value)}</span></div>'
        for label, value in stats
    )
    critic_detail = view.critic_line
    if view.critic_reasons:
        critic_detail = f"{critic_detail} Reasons: {'; '.join(view.critic_reasons)}"
    elif not view.critic_accepted:
        critic_detail = f"{critic_detail} Reasons were not recorded."
    decisions = ""
    for item in view.decisions:
        claim = f" Claim {_esc(item.claim_id)}." if item.claim_id else ""
        decisions += f'<p class="decision"><strong>Human decision.</strong> {_esc(item.rationale)}{claim}</p>'
    if not decisions:
        decisions = '<p class="decision"><strong>Human decision.</strong> None recorded.</p>'
    return (
        '<section class="summary" id="summary" aria-labelledby="summary-h">'
        '<h2 id="summary-h">Summary</h2>'
        f'<div class="stats">{cards}</div>'
        f'<p class="chips" aria-label="Claim grades">{_grade_chips(view)}</p>'
        f'<p class="critic"><strong>Critic outcome.</strong> {_esc(critic_detail)}</p>'
        f"{decisions}</section>"
    )


def _key(view: ReportView) -> str:
    groups = []
    for group, rows in KEY_TABLE_GROUPS:
        groups.append(
            f'<tr class="group"><th colspan="3" scope="colgroup">{_esc(group)}</th></tr>'
        )
        for term, meaning, use in rows:
            groups.append(
                "<tr>"
                f'<th scope="row" class="term nosort">{_esc(term)}</th>'
                f"<td>{_esc(meaning)}</td>"
                f"<td>{_esc(use)}</td>"
                "</tr>"
            )
    note = (
        f"Graded under policy schema version {view.policy_schema_version}. "
        "Full definitions: docs/design.md (Source tiering and claim grading) "
        "and docs/runbook.md."
    )
    return (
        '<section id="key"><h2>How to read this report</h2>'
        '<p class="note">Source tiers say what a source is allowed to do. '
        "Claim grades say how far a claim can be relied on.</p>"
        '<div class="table-wrap key-table-wrap">'
        '<table class="key-table">'
        "<thead><tr>"
        '<th class="nosort" scope="col">Term</th>'
        '<th class="nosort" scope="col">Meaning</th>'
        '<th class="nosort" scope="col">How to use it</th>'
        f"</tr></thead><tbody>{''.join(groups)}</tbody></table></div>"
        f'<p class="note">{_esc(note)}</p></section>'
    )


def _plan(view: ReportView) -> str:
    rows = (
        f"<li>Version: {_esc(view.plan_version)}</li>"
        f"<li>Content hash: {_esc(view.plan_hash)}</li>"
        f"<li>Critic review: {_esc(view.critic_line)}</li>"
        + "".join(f"<li>{_esc(note)}</li>" for note in view.governance_notes)
    )
    if view.critic_reasons:
        listed = "".join(f"<li>{_esc(reason)}</li>" for reason in view.critic_reasons)
        rows += f"<li>Critic reasons:<ul>{listed}</ul></li>"
    elif not view.critic_accepted:
        rows += "<li>Critic reasons: not recorded.</li>"
    return (
        '<section id="plan"><h2>Approved plan</h2>'
        '<details class="block"><summary>Plan version, content hash, and critic note</summary>'
        f'<ul class="plain">{rows}</ul></details></section>'
    )


def _findings(view: ReportView) -> str:
    if view.findings:
        note = f'<p class="note">{_esc(view.findings_note)}</p>' if view.findings_note else ""
        body = note + _claim_cards(view.findings)
    else:
        body = '<p class="lede">None.</p>'
    return f'<section id="findings"><h2>Findings</h2>{body}</section>'


def _flagged(view: ReportView) -> str:
    if view.flagged:
        body = _claim_cards(view.flagged)
    elif view.release_flagged and view.findings:
        body = f'<p class="note">{_esc(FLAGGED_SECTION_POINTER)}</p>'
    else:
        body = "<p>None.</p>"
    return f'<section id="flagged-claims"><h2>Flagged claims</h2>{body}</section>'


def _contested(view: ReportView) -> str:
    if not view.contested:
        body = "<p>None.</p>"
    else:
        chunks = []
        for block in view.contested:
            decision = block.human_decision or "none recorded."
            citations = "".join(_citation_html(item) for item in block.citations)
            chunks.append(
                f'<article class="claim-card" id="{_anchor("claim", block.claim_id)}">'
                f"<h3>{_esc(block.heading)}</h3>"
                f'<p class="claim-id"><span class="id-label">Claim ID</span> '
                f"<code>{_esc(block.claim_id)}</code></p>"
                f"<p><strong>Position for.</strong> {_esc(block.position_for)}</p>"
                f"<p><strong>Position against.</strong> {_esc(block.position_against)}</p>"
                f"<p><strong>Researcher decision.</strong> {_esc(decision)}</p>"
                f"{citations}</article>"
            )
        body = "".join(chunks)
    return f'<section id="contested"><h2>Contested claims and decisions</h2>{body}</section>'


def _decisions(view: ReportView) -> str:
    if not view.decisions and not view.governance_notes:
        items = "<p>None.</p>"
    else:
        rows = []
        for item in view.decisions:
            claim = f" <span class=\"claim-id\">Claim <code>{_esc(item.claim_id)}</code></span>" if item.claim_id else ""
            rows.append(f"<li>{_esc(item.rationale)}{claim}</li>")
        for note in view.governance_notes:
            rows.append(f"<li>{_esc(note)}</li>")
        items = f'<ul class="plain">{"".join(rows)}</ul>'
    return f'<section id="decisions"><h2>Decisions</h2>{items}</section>'


def _limitations(view: ReportView) -> str:
    items = "".join(f"<li>{_esc(item)}</li>" for item in view.limitations)
    inner = f'<ul class="plain">{items}</ul>' if items else "<p>None.</p>"
    block = f'<details class="block"><summary>Limitations</summary>{inner}</details>'
    return f'<section id="limitations"><h2>Limitations</h2>{block}</section>'


def _references(view: ReportView) -> str:
    if not view.references:
        return '<section id="references"><h2>References</h2><p>None.</p></section>'
    intro = (
        f"Unique cited sources ({len(view.references)}), corresponding to "
        f"{view.evidence_cited} evidence records. Click a column header to sort. Filter by tier or claim."
    )
    tiers = sorted({ref.biblio.tier for ref in view.references})
    claims: list[tuple[str, str]] = []
    seen: set[str] = set()
    for group in (*view.findings, *view.flagged, *view.contested):
        if group.claim_id in seen:
            continue
        seen.add(group.claim_id)
        claims.append((group.claim_id, group.heading))
    tier_options = '<option value="all">All</option>' + "".join(
        f'<option value="{_esc(tier)}">{_esc(tier)}</option>' for tier in tiers
    )
    claim_options = '<option value="all">All</option>' + "".join(
        f'<option value="{_esc(claim_id)}">{_esc(_short_label(heading))}</option>' for claim_id, heading in claims
    )
    rows = "".join(_reference_row(ref, _headings(view)) for ref in view.references)
    return (
        '<section id="references"><h2>References</h2>'
        f"<p>{_esc(intro)}</p>"
        '<div class="toolbar">'
        f'<label>Tier <select id="filter-tier">{tier_options}</select></label>'
        f'<label>Claim <select id="filter-claim">{claim_options}</select></label>'
        "</div>"
        '<div class="table-wrap"><table id="ref-table"><thead><tr>'
        "<th scope=\"col\">Authors</th><th scope=\"col\">Year</th><th scope=\"col\">Title</th>"
        "<th scope=\"col\">Venue</th><th scope=\"col\">Tier</th>"
        '<th scope="col" class="nosort">DOI</th><th scope="col" class="nosort">Link</th>'
        "<th scope=\"col\">Evidence IDs</th><th scope=\"col\">Claims</th>"
        f"</tr></thead><tbody>{rows}</tbody></table></div></section>"
    )


def _excluded(view: ReportView) -> str:
    counts = view.counts
    note = (
        f"Retrieved: {counts.retrieved}. Cited: {counts.cited}. "
        f"Excluded or de-prioritised: {counts.excluded}. Unaccounted: {len(counts.unaccounted)}."
    )
    if not view.excluded:
        body = f"<p>{_esc(note)}</p><p>None.</p>"
        return f'<section id="excluded"><h2>Sources excluded or de-prioritised</h2>{body}</section>'
    statuses = sorted({item.status for item in view.excluded})
    reasons = sorted({item.reason_code for item in view.excluded})
    status_options = '<option value="all">All</option>' + "".join(
        f'<option value="{_esc(status)}">{_esc(status)}</option>' for status in statuses
    )
    reason_options = '<option value="all">All</option>' + "".join(
        f'<option value="{_esc(reason)}">{_esc(reason)}</option>' for reason in reasons
    )
    rows = "".join(_excluded_row(item) for item in view.excluded)
    inner = (
        f'<p class="note">{_esc(note)}</p>'
        '<div class="toolbar">'
        '<label>Search <input type="search" id="excl-search" placeholder="Title, DOI, or reason"></label>'
        f'<label>Status <select id="excl-status">{status_options}</select></label>'
        f'<label>Reason <select id="excl-reason">{reason_options}</select></label>'
        "</div>"
        '<div class="table-wrap"><table id="excl-table"><thead><tr>'
        "<th scope=\"col\">Title</th><th scope=\"col\">Status</th><th scope=\"col\">Reason</th>"
        "<th scope=\"col\">Tier</th>"
        '<th scope="col" class="nosort">DOI</th><th scope="col" class="nosort">Link</th>'
        f"</tr></thead><tbody>{rows}</tbody></table></div>"
    )
    return (
        '<section id="excluded"><h2>Sources excluded or de-prioritised</h2>'
        '<details class="block">'
        f"<summary>Show {len(view.excluded)} named "
        f"{'source' if len(view.excluded) == 1 else 'sources'} (filterable)</summary>"
        f"{inner}</details></section>"
    )


def _reproducibility(view: ReportView) -> str:
    rows = [
        f"<li>Run id: {_esc(view.run_id)}</li>",
        f"<li>Policy schema version: {_esc(view.policy_schema_version)}</li>",
        f"<li>LLM mode: {_esc(view.llm_mode)}</li>",
    ]
    rows.extend(
        f"<li>{_esc(model.label)}: {_esc(model.model)} ({_esc(model.family)})</li>" for model in view.models
    )
    if view.mock_note:
        rows.append("<li>The model ids above are configured. No model was called.</li>")
    return (
        '<section id="reproducibility"><h2>Reproducibility</h2>'
        '<details class="block"><summary>Run configuration</summary>'
        f'<ul class="plain">{"".join(rows)}</ul></details></section>'
    )


def _footer(run_label: str) -> str:
    which = f" for run {_esc(run_label)}" if run_label else ""
    return (
        '<footer class="site"><p>KRIOS Shuriken report'
        f"{which}. Source links point at the DOI or the recorded work URL. "
        "This HTML file is self-contained: brand images, CSS, and script are "
        "inlined, and it does not fetch external assets.</p></footer>"
    )


def _claim_cards(claims: tuple[ClaimView, ...]) -> str:
    cards: list[str] = []
    for claim in claims:
        first = claim.sentences[0]
        chips = _chips_for(first.grade, first.flagged, first.contested, first.decision_recorded)
        sentences = []
        for index, sentence in enumerate(claim.sentences, start=1):
            citations = "".join(_citation_html(item) for item in sentence.citations)
            sentences.append(
                '<section class="finding">'
                f"<h4>Finding sentence {index}</h4>"
                f'<p class="finding-text">{_esc(sentence.text)}</p>'
                f'<div class="citations">{citations}</div></section>'
            )
        cards.append(
            f'<article class="claim-card" id="{_anchor("claim", claim.claim_id)}">'
            "<header class=\"claim-head\">"
            f"<h3>{_esc(claim.heading)}</h3>"
            f'<p class="claim-id"><span class="id-label">Claim ID</span> <code>{_esc(claim.claim_id)}</code></p>'
            f'<p class="chips">{chips}</p></header>'
            f'{"".join(sentences)}</article>'
        )
    return "".join(cards)


def _citation_html(citation: CitationView) -> str:
    biblio = citation.biblio
    if biblio is not None and biblio.source_id:
        ident = f'<a class="ev-id" href="#{_anchor("ref", biblio.source_id)}">{_esc(citation.evidence_id)}</a>'
    else:
        ident = f'<span class="ev-id">{_esc(citation.evidence_id)}</span>'
    quote = f"<blockquote><p>{_esc(citation.excerpt)}</p></blockquote>" if citation.excerpt else ""
    return (
        '<article class="citation"><div class="citation-meta">'
        f"{ident}{_tier_chip(citation.tier)}"
        f'<span class="locator">{_esc(citation.locator)}</span></div>'
        f"{_biblio_html(biblio)}{quote}</article>"
    )


def _biblio_html(biblio: Biblio | None) -> str:
    if biblio is None:
        return ""
    label_bits = [bit for bit in (biblio.short_authors, biblio.year) if bit]
    who = ", ".join(label_bits)
    title = biblio.title or biblio.short_title
    if who and title:
        label = f"{who}. {title}"
    else:
        label = who or title
    primary = biblio.doi_url or biblio.work_url
    if label and primary:
        heading = f'<a href="{_esc(primary)}">{_esc(label)}</a>'
    elif label:
        heading = _esc(label)
    else:
        heading = ""
    doi_bits: list[str] = []
    if biblio.doi_url:
        doi_bits.append(f'DOI: <a href="{_esc(biblio.doi_url)}">{_esc(biblio.doi)}</a>')
    elif biblio.doi:
        doi_bits.append(f"DOI: {_esc(biblio.doi)}")
    if biblio.work_url and not (biblio.doi_url and _host_is_doi(biblio.work_url)):
        doi_bits.append(f'<a href="{_esc(biblio.work_url)}">Source link</a>')
    doi_line = f'<span class="doi-line">{" · ".join(doi_bits)}</span>' if doi_bits else ""
    if not heading and not doi_line:
        return ""
    return f'<p class="citation-biblio">{heading}{doi_line}</p>'


def _reference_row(ref: ReferenceView, headings: dict[str, str]) -> str:
    biblio = ref.biblio
    evidence = ", ".join(ref.evidence_ids)
    claim_ids = ref.claim_ids
    claim_links = []
    for claim_id in claim_ids:
        label = _short_label(headings.get(claim_id, claim_id))
        claim_links.append(f'<a href="#{_anchor("claim", claim_id)}">{_esc(label)}</a>')
    claims = ", ".join(claim_links)
    title = biblio.title or "Untitled"
    primary = biblio.doi_url or biblio.work_url
    if primary:
        title_cell = f'<a href="{_esc(primary)}">{_esc(title)}</a>'
    else:
        title_cell = _esc(title)
    doi_cell = f'<a href="{_esc(biblio.doi_url)}">{_esc(biblio.doi)}</a>' if biblio.doi_url else _esc(biblio.doi)
    if biblio.work_url:
        link_cell = f'<a href="{_esc(biblio.work_url)}">Open</a>'
    elif biblio.doi_url:
        link_cell = f'<a href="{_esc(biblio.doi_url)}">Open</a>'
    else:
        link_cell = ""
    authors = biblio.authors or "Author not recorded"
    year = biblio.year or "n.d."
    venue = biblio.venue or "Venue not recorded"
    return (
        f'<tr data-tier="{_esc(biblio.tier)}" data-claims="{_esc(" ".join(claim_ids))}" '
        f'id="{_anchor("ref", biblio.source_id)}">'
        f'<td data-sort="{_esc(authors)}">{_esc(authors)}</td>'
        f'<td data-sort="{_esc(year)}">{_esc(year)}</td>'
        f'<td data-sort="{_esc(title)}">{title_cell}</td>'
        f'<td data-sort="{_esc(venue)}">{_esc(venue)}</td>'
        f'<td data-sort="{_esc(biblio.tier)}">{_tier_chip(biblio.tier)}</td>'
        f"<td>{doi_cell}</td><td>{link_cell}</td>"
        f'<td data-sort="{_esc(evidence)}">{_esc(evidence)}</td>'
        f"<td>{claims}</td></tr>"
    )


def _excluded_row(item: ExcludedView) -> str:
    biblio = item.biblio
    title = item.title
    primary = biblio.doi_url or biblio.work_url
    if primary:
        title_cell = f'<a href="{_esc(primary)}">{_esc(title)}</a>'
    else:
        title_cell = _esc(title)
    doi_cell = f'<a href="{_esc(biblio.doi_url)}">{_esc(biblio.doi)}</a>' if biblio.doi_url else _esc(biblio.doi)
    if biblio.work_url and not (biblio.doi_url and _host_is_doi(biblio.work_url)):
        link_cell = f'<a href="{_esc(biblio.work_url)}">Open</a>'
    elif biblio.work_url or biblio.doi_url:
        link_cell = f'<a href="{_esc(biblio.work_url or biblio.doi_url)}">Open</a>'
    else:
        link_cell = ""
    note_cell = f'<br><small class="reason-note">{_esc(item.note)}</small>' if item.note else ""
    return (
        f'<tr data-status="{_esc(item.status)}" data-reason="{_esc(item.reason_code)}" '
        f'data-tier="{_esc(biblio.tier)}">'
        f'<td data-sort="{_esc(title)}">{title_cell}</td>'
        f'<td data-sort="{_esc(item.status)}">{_esc(item.status)}</td>'
        f'<td data-sort="{_esc(item.reason_code)}">{_esc(item.reason_code)}{note_cell}</td>'
        f'<td data-sort="{_esc(biblio.tier)}">{_esc(biblio.tier)}</td>'
        f"<td>{doi_cell}</td><td>{link_cell}</td></tr>"
    )


def _grade_chips(view: ReportView) -> str:
    chips: list[str] = []
    seen: set[str] = set()
    for claim in (*view.findings, *view.flagged):
        if claim.claim_id in seen or not claim.sentences:
            continue
        seen.add(claim.claim_id)
        sentence = claim.sentences[0]
        chips.append(_grade_chip(_short_label(claim.heading), sentence.grade, sentence.flagged))
    return "".join(chips)


def _grade_chip(label: str, grade: str, flagged: bool) -> str:
    text = f"{label}: {grade}"
    if flagged:
        text = f"{text} · Flagged"
        kind = "chip-flag"
    else:
        kind = _grade_class(grade)
    return f'<span class="chip {kind}">{_esc(text)}</span>'


def _chips_for(grade: str, flagged: bool, contested: bool, decision_recorded: bool = False) -> str:
    parts = [f'<span class="chip {_grade_class(grade)}">Grade: {_esc(grade)}</span>']
    if flagged:
        parts.append('<span class="chip chip-flag">Flagged</span>')
    else:
        parts.append('<span class="chip chip-ok">Not flagged</span>')
    if contested and decision_recorded:
        parts.append('<span class="chip chip-flag">Contested · decision recorded</span>')
    elif contested:
        parts.append('<span class="chip chip-flag">Contested</span>')
    else:
        parts.append('<span class="chip chip-ok">Not contested</span>')
    return "".join(parts)


def _tier_chip(tier: str) -> str:
    kind = {"T1": "chip-tier-t1", "T2": "chip-tier-t2", "T3": "chip-tier-t3"}.get(tier, "chip-unset")
    return f'<span class="chip {kind}">{_esc(tier)}</span>'


def _grade_class(grade: str) -> str:
    return {
        "High": "chip-high",
        "Medium": "chip-medium",
        "Low": "chip-low",
        "Low-Med": "chip-lowmed",
    }.get(grade, "chip-unset")


def _badge_text(view: ReportView) -> str:
    if view.human_edited:
        return "Human-edited, released with flags"
    if view.release_flagged:
        return "Released with flags"
    if view.official_finding_count:
        return "Findings released"
    return "No official finding"


def _badge_class(view: ReportView) -> str:
    if view.release_flagged:
        return ""
    if view.official_finding_count:
        return "badge-ok"
    return "badge-muted"


def _headings(view: ReportView) -> dict[str, str]:
    found: dict[str, str] = {}
    for group in (*view.findings, *view.flagged, *view.contested):
        found.setdefault(group.claim_id, group.heading)
    return found


def _short_label(text: str) -> str:
    words = text.split()
    if len(words) <= 6:
        return text
    return " ".join(words[:6]) + "…"


def _anchor(prefix: str, value: str) -> str:
    slug = "".join(character.lower() if character.isalnum() else "-" for character in value)
    while "--" in slug:
        slug = slug.replace("--", "-")
    slug = slug.strip("-")
    return f"{prefix}-{slug or 'item'}"


def _format_when(value: str) -> str:
    text = value.strip()
    if len(text) < 10 or text[4] != "-" or text[7] != "-":
        return text
    day = text[:10]
    if len(text) >= 16 and text[10] == "T":
        clock = text[11:16]
        if text.endswith("+00:00") or text.endswith("Z"):
            return f"{day} {clock} UTC"
        return f"{day} {clock}"
    return day


def _format_duration(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours} hr {minutes} min {secs} sec (active)"
    if minutes:
        return f"{minutes} min {secs} sec (active)"
    return f"{secs} sec (active)"


def _host_is_doi(url: str) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    return host in {"doi.org", "dx.doi.org"}
