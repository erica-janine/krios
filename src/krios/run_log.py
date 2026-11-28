"""Optional KRIOS run log, and the per-call model log.

An activity log is produced only when requested. When disabled, all calls are
no-ops. Each entry records what a component did and whether a step was machine-
or human-driven, so the researcher knows (not guesses) what machine assistance
produced.

With ``redact`` on, every string in an event is scrubbed before it is written:
the values of the provider key variables, API-key shapes, bearer tokens, and
email addresses become ``[REDACTED]``. :func:`prune_run_logs` applies the
``[run_log]`` retention period to finished run directories. That sweep also
removes the per-call log (``llm_calls.jsonl`` and ``llm_calls/``).

:class:`CallLog` writes one line per model call when the mode is ``summary``
or ``full``. Full mode also writes the prompt and response. Every call-log
string is scrubbed before it is written. The mode cannot turn that off, and
API keys are never written.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

REDACTED = "[REDACTED]"

# Environment variables whose values never belong in a log.
SECRET_ENV_VARS = ("ANTHROPIC_API_KEY", "XAI_API_KEY", "ZOTERO_API_KEY", "OPENALEX_MAILTO")

_SECRET_PATTERNS = (
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bxai-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"(?i)\bbearer\s+(?=[A-Za-z0-9._\-~+/]*\d)[A-Za-z0-9._\-~+/]{16,}=*"),
    re.compile(r"(?i)\b(api[_-]?key|x-api-key|authorization)[\"']?\s*[:=]\s*[\"']?[^\s\"',;]{6,}"),
    re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
)


def redact_text(text: str) -> str:
    """Scrub secrets and email addresses from one string."""
    for name in SECRET_ENV_VARS:
        value = os.environ.get(name, "").strip()
        if len(value) >= 6:
            text = text.replace(value, REDACTED)
    for pattern in _SECRET_PATTERNS:
        text = pattern.sub(REDACTED, text)
    return text


def redact_value(value: Any) -> Any:
    """Scrub every string inside a JSON-like value. Keys are left as they are."""
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {key: redact_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_value(item) for item in value]
    return value


class RunLog:
    """Append-only JSONL activity log; disabled unless ``path`` is given.

    ``clock`` supplies timestamps. Tests pass a deterministic clock so a
    replay writes the same lines. The default clock is the wall clock.
    ``redact`` scrubs each event before it is written.
    """

    def __init__(
        self,
        path: str | Path | None = None,
        *,
        clock: Callable[[], str] | None = None,
        redact: bool = False,
    ) -> None:
        self.path = Path(path) if path else None
        self._clock = clock or (lambda: datetime.now(timezone.utc).isoformat())
        self.redact = redact
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    @property
    def enabled(self) -> bool:
        """Whether logging was requested."""
        return self.path is not None

    def record(self, event: str, actor: str = "agent", **data: Any) -> None:
        """Append one event.

        ``actor`` is ``agent``, ``code``, ``tool``, or ``human``. Governance
        events use ``code`` because the rule, not a model, made the decision.
        """
        if not self.path:
            return
        entry = {
            "ts": self._clock(),
            "event": event,
            "actor": actor,
            **data,
        }
        if self.redact:
            entry = json.loads(json.dumps(entry, default=str))
            entry = redact_value(entry)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, default=str) + "\n")


_EVENTS = "events.jsonl"
_STATE = "state.json"
_TOMBSTONE = "events.pruned.json"
_FINISHED = {"reported", "escalated"}

# Per-call model log. Summary is one JSONL line. Full adds one JSON file per
# call under CALL_LOG_DIR, named in the line's ``detail`` field.
CALL_LOG_FILE = "llm_calls.jsonl"
CALL_LOG_DIR = "llm_calls"
_CALL_LOG_MODES = ("off", "summary", "full")


class CallLog:
    """Append-only per-call model log for one run directory.

    ``off`` writes nothing. ``summary`` writes :data:`CALL_LOG_FILE`, one JSON
    object per call: agent, model, timestamp, tokens in and out, cost,
    duration, and outcome. ``full`` also writes the prompt, system prompt, and
    response under :data:`CALL_LOG_DIR`. Strings are scrubbed with
    :func:`redact_value` before either file is written. A key in the
    environment, an API-key shape, a bearer token, or an email address becomes
    ``[REDACTED]``.
    """

    def __init__(self, run_dir: str | Path, mode: str) -> None:
        if mode not in _CALL_LOG_MODES:
            raise ValueError("call_log must be off, summary, or full")
        self.run_dir = Path(run_dir)
        self.mode = mode
        self.path = self.run_dir / CALL_LOG_FILE
        self.detail_dir = self.run_dir / CALL_LOG_DIR
        self._seq = 0
        self._ready = False
        self._lock = threading.Lock()

    def record(
        self,
        *,
        agent: str,
        model: str,
        prompt: str,
        system: str | None,
        response: str,
        tokens_in: int,
        tokens_out: int,
        cost_usd: float,
        duration_seconds: float,
        outcome: str,
        error: str | None = None,
    ) -> None:
        """Append one call. ``off`` returns without creating a file."""
        if self.mode == "off":
            return
        timestamp = datetime.now(timezone.utc).isoformat()
        entry: dict[str, Any] = {
            "agent": agent,
            "model": model,
            "timestamp": timestamp,
            "tokens_in": int(tokens_in),
            "tokens_out": int(tokens_out),
            "cost_usd": round(float(cost_usd), 6),
            "duration_seconds": round(float(duration_seconds), 6),
            "outcome": outcome,
        }
        if error:
            entry["error"] = error
        with self._lock:
            seq = self._next_seq()
            if self.mode == "full":
                detail_name = f"{CALL_LOG_DIR}/{seq:04d}.json"
                payload = redact_value(
                    {
                        "agent": agent,
                        "model": model,
                        "timestamp": timestamp,
                        "prompt": prompt,
                        "system": system,
                        "response": response,
                        "error": error,
                    }
                )
                self.detail_dir.mkdir(parents=True, exist_ok=True)
                (self.run_dir / detail_name).write_text(
                    json.dumps(payload, indent=2) + "\n", encoding="utf-8"
                )
                entry["detail"] = detail_name
            entry = redact_value(entry)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, default=str) + "\n")

    def _next_seq(self) -> int:
        if self._ready:
            self._seq += 1
            return self._seq
        count = _line_count(self.path) if self.path.is_file() else 0
        highest = count
        if self.detail_dir.is_dir():
            for path in self.detail_dir.glob("*.json"):
                try:
                    highest = max(highest, int(path.stem))
                except ValueError:
                    continue
        self._seq = highest + 1
        self._ready = True
        return self._seq


def render_mismatches(run_dir: str | Path) -> str:
    """Plain-text view of every ``claim_mismatch`` rejection in one run.

    Each line names the source and claim. When the run used the full call
    log, the event also carries the echoed and expected claim text and where
    they split, and the matching per-call detail files are listed so the
    prompt and response can be read with ``krios calls --full``.
    """
    root = Path(run_dir)
    events_path = root / "events.jsonl"
    if not events_path.is_file():
        return "No run log for this run."
    rows: list[dict[str, Any]] = []
    for line in events_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get("event") == "extractor_output_rejected" and event.get("error") == "claim_mismatch":
            rows.append(event)
    if not rows:
        return "No claim_mismatch rejections in this run."
    details = _detail_index(root)
    blocks: list[str] = []
    for row in rows:
        source_id = str(row.get("source_id"))
        blocks.append(f"claim_mismatch source={source_id} claim={row.get('claim_id')}")
        if "echoed_claim" in row:
            blocks.append(f"  expected: {row.get('expected_claim')}")
            blocks.append(f"  echoed:   {row.get('echoed_claim')}")
            blocks.append(
                f"  diff_at={row.get('diff_at')} expected_context={row.get('expected_context')!r} "
                f"echoed_context={row.get('echoed_context')!r}"
            )
        else:
            blocks.append("  claim text not recorded (run without --call-log full)")
        matches = details.get(source_id, [])
        if matches:
            blocks.append(f"  call detail: {', '.join(matches)}")
    blocks.append(f"total claim_mismatch: {len(rows)}")
    return "\n".join(blocks)


def _detail_index(root: Path) -> dict[str, list[str]]:
    """Map Source-Id lines in full-log extractor prompts to their detail files."""
    found: dict[str, list[str]] = {}
    folder = root / CALL_LOG_DIR
    if not folder.is_dir():
        return found
    for path in sorted(folder.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict) or payload.get("agent") != "extractor_evaluator":
            continue
        prompt = str(payload.get("prompt") or "")
        for line in prompt.splitlines():
            if line.startswith("Source-Id: "):
                found.setdefault(line.removeprefix("Source-Id: ").strip(), []).append(f"{CALL_LOG_DIR}/{path.name}")
                break
    return found


def render_calls(run_dir: str | Path, *, agent: str | None = None, full: bool = False) -> str:
    """Plain-text view of one run's per-call log.

    ``agent`` keeps a single role (``researcher``, ``extractor_evaluator``,
    ``critic``, or ``synthesizer``). ``full`` prints the redacted prompt and
    response when that file was written.
    """
    root = Path(run_dir)
    path = root / CALL_LOG_FILE
    if not path.is_file():
        return "No per-call log for this run."
    blocks: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            continue
        if agent and row.get("agent") != agent:
            continue
        cost = float(row.get("cost_usd", 0.0))
        duration = float(row.get("duration_seconds", 0.0))
        blocks.append(
            f"{row.get('agent')} model={row.get('model')} timestamp={row.get('timestamp')} "
            f"tokens_in={row.get('tokens_in')} tokens_out={row.get('tokens_out')} "
            f"cost_usd={cost:.6f} duration_seconds={duration:.6f} outcome={row.get('outcome')}"
        )
        if row.get("error"):
            blocks.append(f"error: {row['error']}")
        if full:
            blocks.extend(_full_detail(root, row.get("detail")))
    if not blocks:
        if agent:
            return f"No calls for agent {agent}."
        return "No per-call log for this run."
    return "\n".join(blocks)


def _full_detail(root: Path, detail: object) -> list[str]:
    if not isinstance(detail, str) or not detail:
        return ["full detail was not recorded for this call."]
    path = (root / detail).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        return ["full detail path is outside the run directory."]
    if not path.is_file():
        return ["full detail file is missing."]
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        return ["full detail file is missing."]
    lines = ["prompt:", str(payload.get("prompt") or "")]
    system = payload.get("system")
    if system:
        lines.extend(["system:", str(system)])
    lines.extend(["response:", str(payload.get("response") or "")])
    if payload.get("error"):
        lines.extend(["error:", str(payload["error"])])
    return lines


def _line_count(path: Path) -> int:
    with path.open(encoding="utf-8") as fh:
        return sum(1 for line in fh if line.strip())


@dataclass(frozen=True)
class PruneResult:
    """What one sweep did. Paths are run directories."""

    pruned: tuple[Path, ...]
    kept: tuple[Path, ...]
    skipped_open: tuple[Path, ...]


def prune_run_logs(
    root: str | Path,
    retention_days: int | None,
    *,
    now: datetime | None = None,
    dry_run: bool = False,
) -> PruneResult:
    """Delete run logs from finished runs older than ``retention_days``.

    ``root`` is a run directory or a folder of run directories. A run is
    finished when it has a report, or it is escalated with no open card. A
    run still waiting for a person is never pruned. Age is ``events.jsonl``
    when that file exists, otherwise ``llm_calls.jsonl``. The sweep removes
    both files and the ``llm_calls/`` prompt directory. A pruned run keeps its
    state, evidence store, and report, plus ``events.pruned.json`` recording
    when and how many events and call-log lines were removed.
    ``retention_days`` of None keeps everything.
    """
    base = Path(root)
    instant = now or datetime.now(timezone.utc)
    pruned: list[Path] = []
    kept: list[Path] = []
    skipped: list[Path] = []
    if retention_days is None:
        return PruneResult((), (), ())
    cutoff = instant - timedelta(days=retention_days)
    candidates = [base] if (base / _STATE).is_file() else sorted(p for p in base.iterdir() if (p / _STATE).is_file())
    for run_dir in candidates:
        stamp = _log_stamp(run_dir)
        if stamp is None:
            continue
        if stamp > cutoff:
            kept.append(run_dir)
            continue
        if not _finished(run_dir):
            skipped.append(run_dir)
            continue
        pruned.append(run_dir)
        if dry_run:
            continue
        _delete_logs(run_dir, instant=instant, retention_days=retention_days, modified=stamp)
    return PruneResult(tuple(pruned), tuple(kept), tuple(skipped))


def _log_stamp(run_dir: Path) -> datetime | None:
    """Modification time of the log that decides this run's age."""
    events = run_dir / _EVENTS
    if events.is_file():
        return datetime.fromtimestamp(events.stat().st_mtime, tz=timezone.utc)
    calls = run_dir / CALL_LOG_FILE
    if calls.is_file():
        return datetime.fromtimestamp(calls.stat().st_mtime, tz=timezone.utc)
    return None


def _delete_logs(run_dir: Path, *, instant: datetime, retention_days: int, modified: datetime) -> None:
    events = run_dir / _EVENTS
    calls = run_dir / CALL_LOG_FILE
    detail = run_dir / CALL_LOG_DIR
    events_removed = _line_count(events) if events.is_file() else 0
    call_lines = _line_count(calls) if calls.is_file() else 0
    detail_files = list(detail.glob("*.json")) if detail.is_dir() else []
    tombstone = {
        "pruned_at": instant.isoformat(),
        "retention_days": retention_days,
        "events_removed": events_removed,
        "call_log_lines_removed": call_lines,
        "call_detail_files_removed": len(detail_files),
        "log_last_modified": modified.isoformat(),
    }
    (run_dir / _TOMBSTONE).write_text(json.dumps(tombstone, indent=2) + "\n", encoding="utf-8")
    if events.is_file():
        events.unlink()
    if calls.is_file():
        calls.unlink()
    if detail.is_dir():
        shutil.rmtree(detail)


def _finished(run_dir: Path) -> bool:
    try:
        state = json.loads((run_dir / _STATE).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    phase = state.get("phase")
    if phase not in _FINISHED:
        return False
    if phase == "reported":
        return True
    cards = state.get("cards", [])
    return not any(isinstance(card, dict) and card.get("status") == "open" for card in cards)
