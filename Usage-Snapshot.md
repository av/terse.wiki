# The Usage Snapshot: Where the Number Comes From

**terse reads `cachedUsageUtilization` from `~/.claude.json` — the usage snapshot Claude Code caches for itself and refreshes from the account usage endpoint. These are the same numbers `/usage` draws its bars from.** terse does not count tokens, parse transcripts, or call any API.

---

## The file

Default location: `~/.claude.json`. With `CLAUDE_CONFIG_DIR` set, terse checks `$CLAUDE_CONFIG_DIR/.claude.json` first and falls back to the home-directory copy. The first file that actually contains a snapshot wins — some installs leave a stub in the scoped directory.

## The shape

```json
{
  "cachedUsageUtilization": {
    "fetchedAtMs": 1789339683602,
    "utilization": {
      "five_hour":        { "utilization": 78, "resets_at": "2026-09-16T15:40:00Z", "remaining_dollars": null, "limit_dollars": null },
      "seven_day":        { "utilization": 41, "resets_at": "2026-09-19T09:00:00Z" },
      "seven_day_opus":   null,
      "seven_day_sonnet": null
    }
  }
}
```

| Field | Used for |
| --- | --- |
| `fetchedAtMs` | Snapshot age → the staleness rules |
| `utilization` (per window) | The percentage the tier is matched against |
| `resets_at` | `resets in …` and the elapsed/pace calculation |
| `remaining_dollars` | An optional `$X left` clause, when numeric |
| `limit_dollars`, `used_dollars` | Read and carried through to `--json`; not currently rendered |

`null` windows and windows without a numeric `utilization` are skipped entirely.

Inspect your own snapshot:

```bash
node -e "console.log(JSON.stringify(require(require('os').homedir()+'/.claude.json').cachedUsageUtilization, null, 2))"
```

Or, safer and formatted:

```bash
node scripts/cli.js status --json
```

---

## The four windows

| Key | Label | Span |
| --- | --- | --- |
| `five_hour` | `5-hour` | 5 hours |
| `seven_day` | `weekly` | 7 days |
| `seven_day_opus` | `weekly (Opus)` | 7 days |
| `seven_day_sonnet` | `weekly (Sonnet)` | 7 days |

Which of these your account has depends on your plan. Pro accounts typically expose the 5-hour and weekly windows; Max accounts may additionally expose the per-model weekly windows.

**The binding window is whichever has the highest used percentage.** It is the one that will actually stop you, and it is the only one quoted to the model. `terse status` marks it `<- binding`.

---

## Used vs elapsed: the column that matters

A percentage on its own is not actionable.

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-pace.png" alt="The same 78% used in three situations: 68% into the window is ordinary, 20% in will not last the afternoon, 95% in is nearly over anyway." width="100%">

terse derives, per window:

```
remainingMs = resets_at − now                       how long until it refills
elapsedPct  = (span − remainingMs) / span × 100      how much of the window is gone
aheadOfPace = usedPct − elapsedPct                   burn relative to the clock
```

| Used | Elapsed | Ahead of pace | Reading |
| --- | --- | --- | --- |
| 78% | 68% | +10 | Ordinary. Roughly on track. |
| 78% | 20% | +58 | This window will not survive the afternoon. |
| 78% | 95% | −17 | Nearly over anyway. Low pressure. |

When `aheadOfPace` exceeds `paceSlackPoints` (default 10), the nudge header says so explicitly: *"burning ahead of the clock by 58 points."* Spending **slower** than the clock is never mentioned.

A window whose `resets_at` has already passed reads as 100% elapsed. Claude Code refreshes it on the next request.

---

## Freshness and the two thresholds

The snapshot is refreshed **by Claude Code**, not by terse. Its age is `now − fetchedAtMs`.

| Age | Behaviour |
| --- | --- |
| under `staleAfterMinutes` (45) | Injected normally. |
| 45 → `silentAfterMinutes` (360) | Injected, with `snapshot 1h 10m old` appended to the header. |
| over 360 minutes | **Nothing is injected.** The [tool ceiling](Tool-Ceiling) also stands down. |

The reasoning, from `scripts/config.js`:

> Acting on a stale number is worse than acting on none.

A snapshot six hours old predates a whole 5-hour window. Quoting it would be worse than saying nothing.

Both thresholds are tunable — see [Configuration](Configuration).

---

## Why not recount tokens from transcripts?

This is a deliberate architectural choice, and the main thing that distinguishes terse from usage trackers that parse `~/.claude/projects/**/*.jsonl`.

**A local recount drifts from the account** the moment any of these happens:

- a second machine spends against the same limit,
- a subagent or background task runs outside the transcript you are reading,
- another editor or IDE extension uses the same account,
- cache reads and writes are priced differently than a naive token sum assumes.

The account endpoint is the only thing that knows what you actually have left — and Claude Code already asks it and caches the answer. terse reads that cache rather than maintaining a competing one.

**The cost of this choice** is the one stated in the README's caveat: the snapshot is only as fresh as your last interactive request on this machine. terse handles that with silence rather than with a guess.

**The benefit** is that terse is never confidently wrong. Every number it shows the model came from the account.

---

## When there is no snapshot

```
No usage snapshot found (no-snapshot).
Claude Code writes one to ~/.claude.json after a request. Run a prompt and try again.
```

Reasons, in rough order of likelihood:

1. **Claude Code has never run interactively on this machine.** Send one prompt.
2. **A `CLAUDE_CONFIG_DIR` install** writing somewhere terse is not looking — check the variable is exported in the same shell.
3. **An account or plan without usage windows.** Nothing to report; terse stays quiet by design.
4. **A malformed `~/.claude.json`.** The parse fails, is caught, and reads as no snapshot. Validate the file.

The related `no-windows` reason means the file had a `cachedUsageUtilization` block but no window carried a numeric `utilization`.

More in [Troubleshooting](Troubleshooting).

---

## Related

- [How It Works](How-It-Works) — the full pipeline
- [Configuration](Configuration) — `staleAfterMinutes`, `silentAfterMinutes`, `paceSlackPoints`
- [CLI Reference](CLI-Reference) — reading the snapshot yourself
- [Security and Privacy](Security-and-Privacy) — what is read and what is never sent
