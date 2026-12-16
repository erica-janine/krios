"""MkDocs hooks for the KRIOS documentation site.

Both hooks leave the Markdown sources unchanged, so the pages read the same
when browsed on GitHub.

- GitHub alerts (> [!NOTE]) are rendered as Material admonitions.
- A relative link that leaves the docs folder (for example ../examples/...)
  is rewritten to the matching file on GitHub, because the built site only
  contains the docs folder.
"""

from __future__ import annotations

import posixpath
import re

_KINDS = {
    "NOTE": "note",
    "TIP": "tip",
    "IMPORTANT": "important",
    "WARNING": "warning",
    "CAUTION": "danger",
}
_ALERT = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$")
_LINK = re.compile(r"(\]\()([^)\s]+)(\))")
_FENCE = "```"


def _alerts(markdown: str) -> str:
    lines = markdown.split("\n")
    out: list[str] = []
    i = 0
    in_fence = False
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith(_FENCE):
            in_fence = not in_fence
        match = None if in_fence else _ALERT.match(line)
        if not match:
            out.append(line)
            i += 1
            continue
        kind = _KINDS[match.group(1)]
        out.append(f'!!! {kind} "{match.group(1).capitalize()}"')
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            body = lines[i][1:]
            body = body[1:] if body.startswith(" ") else body
            out.append(("    " + body) if body else "")
            i += 1
    return "\n".join(out)


def _outside_links(markdown: str, page_dir: str, repo_url: str) -> str:
    def fix(match: re.Match[str]) -> str:
        target = match.group(2)
        if re.match(r"^([a-z][a-z0-9+.-]*:|#|/)", target, re.IGNORECASE):
            return match.group(0)
        path, sep, anchor = target.partition("#")
        resolved = posixpath.normpath(posixpath.join(page_dir, path))
        if not resolved.startswith(".."):
            return match.group(0)
        repo_path = posixpath.normpath(posixpath.join("docs", resolved))
        return f"{match.group(1)}{repo_url}/blob/main/{repo_path}{sep}{anchor}{match.group(3)}"

    out: list[str] = []
    in_fence = False
    for line in markdown.split("\n"):
        if line.lstrip().startswith(_FENCE):
            in_fence = not in_fence
        out.append(line if in_fence else _LINK.sub(fix, line))
    return "\n".join(out)


def on_page_markdown(markdown: str, page, config, **_: object) -> str:
    page_dir = posixpath.dirname(page.file.src_uri)
    repo_url = str(config["repo_url"]).rstrip("/")
    return _outside_links(_alerts(markdown), page_dir, repo_url)
