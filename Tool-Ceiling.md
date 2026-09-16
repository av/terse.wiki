# Tool Ceiling — the Opt-In Hard Stop

**The ceiling denies specific tool calls once the binding usage window passes a threshold (95% by default). It is off by default** — a hook that blocks work is a bigger promise than a hook that talks.

Everything else terse does is advisory: it tells the model about the budget and trusts it to respond. The ceiling is the one place terse takes the decision away.

---

## Enabling it

```json
{ "ceiling": { "enabled": true } }
```

in `~/.config/terse/config.json`. The `ceiling` object is shallow-merged with the defaults, so this single field is enough — `at` stays 95 and `tools` stays the default list.

Full configuration:

```json
{
  "ceiling": {
    "enabled": true,
    "at": 95,
    "tools": ["WebSearch", "WebFetch", "Task"]
  }
}
```

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `enabled` | boolean | `false` | Master switch; `false` makes the `PreToolUse` hook a no-op |
| `at` | number | `95` | Percentage of the binding window past which denial begins |
| `tools` | string[] | `["WebSearch","WebFetch","Task"]` | Exact tool names to deny |

---

## What the model sees

When a denial fires, the `PreToolUse` hook emits:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "5-hour limit is 96% used, resets in 12m. WebSearch is blocked past 95%. Finish with what you already have, or tell the user what is left and stop."
  }
}
```

The reason is written to be *read*, not just logged. It gives the model three things: the number, the rule, and an instruction for what to do instead. A bare "denied" invites a retry loop; this does not.

---

## Why these three tools by default

`WebSearch`, `WebFetch`, and `Task` share one property: **their cost is unbounded at the moment of the call.**

- **`WebSearch`** returns an unpredictable volume of text into context.
- **`WebFetch`** can pull an arbitrarily large page.
- **`Task`** spawns a subagent whose entire session bills against the same account. It is the most expensive single call in Claude Code.

At 95% used, one of these can be the difference between a clean finish and a hard stop mid-edit. By contrast `Read`, `Edit`, and `Bash` have costs roughly proportional to something you already chose, and blocking them tends to break the session rather than economise it.

---

## Choosing your own tool list

Names are matched **exactly and case-sensitively** against the `tool_name` in the hook payload.

**Also block broad search:**

```json
{ "ceiling": { "enabled": true, "at": 93, "tools": ["WebSearch", "WebFetch", "Task", "Glob", "Grep"] } }
```

**Only stop subagents — the single biggest spend:**

```json
{ "ceiling": { "enabled": true, "at": 90, "tools": ["Task"] } }
```

**Block writes near the ceiling, forcing a report instead of a half-edit:**

```json
{ "ceiling": { "enabled": true, "at": 97, "tools": ["Edit", "Write", "NotebookEdit"] } }
```

This last one is aggressive. It is the right shape only if you would rather have an accurate status report than a partially applied change.

To find the exact name of a tool, check the tool-call entries in your session transcript, or run:

```bash
echo '{"tool_name":"YourToolName"}' | node scripts/hook.js --event PreToolUse
```

With the ceiling enabled and the window above `at`, a correctly named tool prints deny JSON; a mismatched name prints nothing.

MCP tools use their fully-qualified names — for example `mcp__server__tool`.

---

## When the ceiling does *not* fire

Every one of these results in the call being allowed through:

| Condition | Why |
| --- | --- |
| `ceiling.enabled` is `false` | Default. The hook returns immediately. |
| `TERSE_OFF=1` | The master switch precedes everything. |
| The tool is not in `tools` | Exact-match only. |
| No usage snapshot could be read | Never block on an unknown. |
| Snapshot older than `silentAfterMinutes` (360) | Never block on a stale number. |
| Binding window below `at` | Not there yet. |
| Any unexpected error | Silent `exit 0` — the call proceeds. |

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-ceiling.png" alt="Five guards that each allow the call through, and the one path where every guard passed and the call is denied." width="100%">

**The ceiling fails open, always.** A bug in terse can cost you tokens; it cannot stop you working.

---

## Choosing a threshold

| `at` | Character |
| --- | --- |
| 98 | Emergency brake only. Fires rarely; by then the window is nearly gone anyway. |
| **95** | Default. The last stretch, where one subagent can end the session. |
| 90 | Aligns with the `land` tier — the nudge says "close things down" and the ceiling enforces it. |
| below 85 | Not recommended. You will hit denials during ordinary work and start fighting them. |

Setting `at` below your `land` tier produces denials before the model has been told to wind down — confusing for the model and for you. Keep `ceiling.at` at or above your highest tier.

---

## Should you enable it?

**Yes, if:**

- You run long unattended or overnight sessions where nobody is watching the bar.
- Your workflow spawns subagents, and one accidental fan-out can burn a window.
- You have been burned by a hard stop mid-edit and would trade capability for a clean landing.

**No, if:**

- You work interactively and can read `/usage` yourself.
- Your sessions genuinely need `WebSearch` or `Task` right up to the limit.
- You would rather the model tell you it is out of budget than be prevented from trying.

The nudge alone — the default configuration — changes behaviour for most workflows. Enable the ceiling when advice has demonstrably not been enough.

---

## Related

- [Configuration](Configuration) — the full config reference
- [Budget Tiers](Budget-Tiers) — the advisory layer beneath the ceiling
- [How It Works](How-It-Works) — the `PreToolUse` hook in the pipeline
