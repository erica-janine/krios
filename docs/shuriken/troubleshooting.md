# When things go wrong

**What you'll learn:** how to recover from provider errors, retry failed reads,
inspect model calls, handle time limits, stop a run, clean up old logs, and
what Shuriken can't do yet.

## Quick fixes

| What you see | What it means | What to do |
|---|---|---|
| `A mock run needs --scripts. A live run needs KRIOS_LLM=live.` | You ran `krios run` without scripts while in mock mode | For practice, use the synthetic scenario's `--fixtures` and `--scripts`. For a real run, `export KRIOS_LLM=live` |
| `a researcher decision requires a reason` | `--reason` was empty | Add a real reason |
| `choice must be one of: ...` | That choice isn't on this card | Pick one of the listed choices |
| `A plan change requires a different scope or different queries` | Your edited scope matches the current one | Change the scope wording |
| `The run is stopped` | The run was stopped with `krios stop` | Start a new run in a new `--run-dir` |
| A provider error with its status and message | The provider rejected the call (for example, a low credit balance) | Fix the cause, then `krios resume` (below) |
| `researcher (claude-opus-5-5): POST api.anthropic.com timed out after 300 s` | One model call hit its 300-second timeout. Timeouts aren't retried | `krios resume` (below) |

## A provider error or low credit: `krios resume`

If a model call fails (for example, the provider returns an error because your
credit balance is too low), top up or fix the cause, then run:

```bash
krios resume --run-dir runs/live
```

`krios resume` reconciles `state.json` with the run log and the evidence store,
retries extractor calls that failed in the provider, and continues until the
next blocking card. It doesn't decide any card for you. It still goes through
the budget meter. In the published evaluation, one run recovered from a
model-call timeout with a single resume.

Don't confuse it with `--choice resume` on a `budget_or_cap` card. That one is
a budget grant; `krios resume` is crash recovery.

## Re-reading sources: `krios reextract`

```bash
krios reextract --run-dir runs/live
```

This retries only the extractor calls that failed because the provider or the
network failed. A malformed model reply stays rejected and isn't sent again.
The retry goes through the budget meter: if the ceiling is already spent, the
run stops at a `budget_or_cap` card without calling the model.

## Looking at model calls: `krios calls`

```bash
krios calls --run-dir runs/live
krios calls --run-dir runs/live --agent critic
krios calls --run-dir runs/live --full
krios calls --run-dir runs/live --mismatches
```

Each line shows one call. From the mock run:

```text
researcher model=mock timestamp=2026-11-29T21:45:22.410462+00:00 tokens_in=0 tokens_out=0 cost_usd=0.000000 duration_seconds=0.000019 outcome=ok
```

- `--agent` limits the list to `researcher`, `extractor_evaluator`, `critic`, or
  `synthesizer`.
- `--full` prints the redacted prompt and response, if the run used
  `--call-log full`.
- `--mismatches` lists `claim_mismatch` rejections (the Extractor-Evaluator
  echoed a claim that code didn't accept as the one it was given). With a full
  call log, it also shows where the echoed and expected text split.

Logs are redacted as they're written: provider keys, bearer tokens, and email
addresses become `[REDACTED]`.

## Sources that didn't load

If OpenAlex or Zotero fails to load (for example, no `OPENALEX_MAILTO`), the run
logs `adapter_unavailable` and continues with the sources that did load.
`krios status` lists `unavailable_adapters` and any `skipped_queries`, and the
report lists skipped searches under Limitations. With the shipped
`missing_adapter = "block"`, you can't approve a plan that names a source that
didn't load. Configure it, then continue the run, and skipped queries are
retried.

## Time limits, the step cap, and stopping

- **Active time.** A run gets 1,800 seconds of active work. Waiting at a card
  doesn't count. A long live run can reach the limit during synthesis; that
  stops at a `budget_or_cap` card (`WALL_CLOCK`), and `--choice resume` grants
  another 1,800 seconds and another $5.00 ceiling.
- **Steps.** `krios run --max-steps` sets the step cap (20 by default). Reaching
  it opens a `budget_or_cap` card (`STEP_CAP`).
- **More room up front.** To give a run a higher cost ceiling before resuming,
  raise `per_run_cost_ceiling_usd` in `config/policy.toml`.
- **Stopping on purpose.**

  ```bash
  krios stop --run-dir runs/live --reason "Stop this follow-up"
  ```

  The run stops before its next step and writes no finding.

## Cleaning up old logs: `krios prune-logs`

Logs are kept for 90 days (`[run_log].retention_days`). To apply that:

```bash
krios prune-logs --root runs --dry-run   # list what would go
krios prune-logs --root runs
```

On a runs folder holding the mock run and its replay, with nothing old enough to prune:

```text
retention_days=90 would prune=0 within_retention=2 open=0
```

Only finished runs are pruned. Each keeps `state.json`, the evidence store, and
`report.md`, plus an `events.pruned.json` tombstone. A pruned run can no longer
be replayed.

## One virtualenv, several checkouts

`pip install -e .` ties the virtualenv to the checkout you ran it from. If you
have several copies of the repository, run `pip install -e .` again from the
one you want, or check which code you're loading:

```bash
python -c "import krios; print(krios.__file__)"
```

## Known limitations

Shuriken is honest about what it can't do yet:

- **Low-credibility-only claims.** A claim whose only sources fall below the
  credibility cutoff reads as having zero sources and doesn't get `TIER3_ONLY`.
  It is still graded Low and flagged
  ([issue #19](https://github.com/erica-janine/krios/issues/19)).
- **No committed evidence, no draft.** A run with no committed evidence can't
  synthesize a draft. It ends on a draft-review card with no report. It stops
  safely, without a finding
  ([issue #18](https://github.com/erica-janine/krios/issues/18)).
- **The active-time cap is a hard stop.** On a long live run, the 1,800-second
  limit can fire in the middle of synthesis. That's by design; grant more time
  with `--choice resume`.
- **The thresholds are provisional.** The sufficiency threshold, credibility
  weights, and the scholarly-book tier ceiling are marked `provisional = true`
  in `config/policy.toml`, and the currency window is unset.

See the [evaluation](../evaluation.md#what-the-runs-found) for the full
list of what testing found.

**Next:** [Reference](reference.md).
