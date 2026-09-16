# How terse Works

**terse is two Claude Code hooks over a file read.** On every prompt it reads the account usage snapshot Claude Code already caches, picks the window closest to stopping you, and — if that window is past a threshold — writes a short `<budget>` block to stdout, which Claude Code appends to the model's context for that turn.

There is no daemon, no network call, no token counting, and no state. Every run is a fresh read of a JSON file.

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-pipeline.png" alt="Five steps: UserPromptSubmit fires, read the snapshot, pick the binding window, match a tier, write the budget block to stdout." width="100%">

---

## The pipeline, end to end

```
you press enter
      │
      ▼
Claude Code fires the UserPromptSubmit hook
      │  (payload on stdin, 5s timeout)
      ▼
scripts/hook.js
      │
      ├─ TERSE_OFF set?  ──────────────► exit 0, silent
      │
      ├─ config.load()   ← ~/.config/terse/config.json
      │
      ├─ usage.read()    ← ~/.claude.json → cachedUsageUtilization
      │                    · normalise each window
      │                    · compute elapsed % from resets_at
      │                    · pick the binding window (highest used %)
      │
      ├─ nudge.build()   · snapshot too old?   ──► null
      │                  · below first tier?   ──► null
      │                  · else render <budget> block
      │
      ▼
stdout ──► appended to the model's context for this turn
      │
      ▼
the model answers, having read the constraint
```

---

## The two hooks

terse registers both in [`hooks/hooks.json`](https://github.com/av/terse/blob/main/hooks/hooks.json).

### `UserPromptSubmit` — the soft edge, always on

```json
{
  "type": "command",
  "command": "node \"${CLAUDE_PLUGIN_ROOT}/scripts/hook.js\" --event UserPromptSubmit",
  "timeout": 5,
  "statusMessage": "Checking budget"
}
```

Anything this hook writes to stdout is appended to the model's context for the current turn. That is the entire injection mechanism — terse writes the `<budget>` block, or writes nothing.

`statusMessage` is what you see in the Claude Code UI while the hook runs: *Checking budget*.

### `PreToolUse` — the hard edge, opt-in

```json
{ "matcher": ".*", "hooks": [{ "type": "command", "command": "node ... --event PreToolUse", "timeout": 5 }] }
```

Matches every tool call, but **returns immediately unless `ceiling.enabled` is `true` in your config**. When enabled and the binding window is past `ceiling.at`, it emits a `permissionDecision: "deny"` with a readable reason, so the model adapts rather than retries blindly.

Off by default. A hook that blocks work is a bigger promise than a hook that talks. See [Tool Ceiling](Tool-Ceiling).

---

## Choosing the binding window

Claude Code's snapshot can hold up to four windows:

| Key | Label | Span |
| --- | --- | --- |
| `five_hour` | `5-hour` | 5 hours |
| `seven_day` | `weekly` | 7 days |
| `seven_day_opus` | `weekly (Opus)` | 7 days |
| `seven_day_sonnet` | `weekly (Sonnet)` | 7 days |

Windows missing from the snapshot, or whose `utilization` is not a number, are skipped.

**The binding window is whichever has the highest used percentage** — the one that will actually stop the work. Only that window is mentioned to the model. Reporting three windows when one of them is the constraint is noise, and noise costs tokens too.

---

## Turning `resets_at` into pace

A percentage alone cannot say whether 60% is early and alarming or late and fine. terse computes:

```
remainingMs = resets_at − now
elapsedPct  = (span − remainingMs) / span × 100
aheadOfPace = usedPct − elapsedPct
```

`aheadOfPace` positive means you are spending faster than the window refills. When it exceeds `paceSlackPoints` (default 10), the header gains a clause:

> `5-hour limit 60% used, resets in 3h 30m, burning ahead of the clock by 30 points.`

A window whose reset time has already passed reads as 100% elapsed; Claude Code refreshes it on the next request.

---

## Rendering the block

[`scripts/nudge.js`](https://github.com/av/terse/blob/main/scripts/nudge.js) assembles four parts:

1. **Header** — the whole argument in one sentence: what is binding, how far in, how long until it refills, plus optional pace and dollars-remaining and snapshot-age clauses.
2. **Directives** — the 2–3 lines for the matched tier.
3. **The scope guard** — *"This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it."* This line is present at every tier and is the reason terse does not degrade output quality.
4. **`<budget>` tags** — a named block the model can recognise and reason about separately from your request.

Full directive text per tier: [Budget Tiers](Budget-Tiers).

---

## Silence as the default

terse returns `null` — injects nothing — in all of these cases:

| Condition | Why |
| --- | --- |
| `TERSE_OFF=1` | You said so. |
| No snapshot found | Nothing to report. |
| No usable windows in the snapshot | Same. |
| Snapshot older than `silentAfterMinutes` (default 360) | Acting on a stale number is worse than acting on none. |
| Binding window below the lowest tier (default 50%) | A budget line on every prompt is itself a cost. |

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-silence.png" alt="Five conditions that produce silence, and the one remaining case that produces a budget block." width="100%">

Between `staleAfterMinutes` (45) and `silentAfterMinutes` (360) terse still speaks, but attaches the snapshot's age to the header so the model discounts it appropriately.

---

## Every failure is silent

From the top of `scripts/hook.js`:

> Every failure path here is silent: a usage nudge is never worth breaking a prompt over, so anything unexpected exits 0 with no output.

Concretely:

- Unreadable or malformed `~/.claude.json` → caught, treated as no snapshot.
- Unreadable or malformed config → falls back to defaults.
- No stdin piped in → a 2-second timer resolves the read so the prompt never hangs.
- Any uncaught exception → `.catch(() => process.exit(0))`.
- The hook itself has a 5-second timeout in `hooks.json` as a final backstop.

You should never see a terse error in a transcript. If you do, that is a bug — please [file it](https://github.com/av/terse/issues).

---

## Why not count tokens from transcripts?

Because a local recount drifts from the account the moment a second machine, a subagent, or another editor spends against the same limit. The account endpoint is the only thing that knows what you actually have left, and Claude Code already caches its answer.

terse reads that cache. It does not maintain a competing one. The trade-off — the snapshot is only as fresh as your last interactive request — is handled by the staleness rules above rather than by rebuilding the number locally.

See [Usage Snapshot](Usage-Snapshot) for the file format and refresh behaviour.

---

## Source map

| File | Responsibility |
| --- | --- |
| `hooks/hooks.json` | Hook registration, timeouts, matchers |
| `scripts/hook.js` | Entrypoint: stdin, event routing, stdout, silent failure |
| `scripts/usage.js` | Read and normalise the snapshot; pick the binding window |
| `scripts/nudge.js` | Tier matching and `<budget>` block rendering |
| `scripts/config.js` | Defaults, user config merge, `TERSE_OFF` |
| `scripts/cli.js` | `terse status` — human and `--json` output |

Roughly 480 lines of dependency-free JavaScript. Detail: [Architecture](Architecture).
