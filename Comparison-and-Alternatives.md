# Comparison and Alternatives

**Most Claude Code usage tools are instruments: they show you numbers. terse is a control: it shows the model numbers.** If you want a dashboard, use one of the alternatives below — or use both, since they do not overlap.

---

## The one distinction that matters

| | Audience | Output | Effect |
| --- | --- | --- | --- |
| `/usage`, dashboards, statusline widgets | **you** | bars, tables, projections | you decide to slow down |
| **terse** | **the model** | a `<budget>` block of directives | the model works tighter |

A usage bar at 78% is information. It becomes a saving only when a human notices it, interprets it, and changes instruction. terse removes the human from that loop.

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-audience.png" alt="/usage draws a bar read by you, so you decide to slow down. terse writes a budget block read by the model, so it works tighter on its own." width="100%">

---

## terse vs `/usage`

`/usage` is built into Claude Code and reads the same account snapshot terse does.

| | `/usage` | terse |
| --- | --- | --- |
| Shows you the numbers | Yes, as bars | Via `terse status`, on demand |
| Shows the model the numbers | **No** | **Yes** |
| Triggers a snapshot refresh | Yes | No — reads the cache |
| Changes behaviour | Only if you act | Automatically, above 50% |
| Elapsed / pace | No | Yes — used % vs window elapsed % |

They are complementary. `/usage` is the authoritative live check; terse is the standing instruction.

---

## terse vs transcript-parsing usage trackers

Tools in this family — ccusage, Claude Code Usage Monitor, and similar — read `~/.claude/projects/**/*.jsonl`, sum tokens, price them, and present cost breakdowns, burn rates, and projections.

| | Transcript trackers | terse |
| --- | --- | --- |
| Data source | Local session transcripts | The account snapshot Claude Code caches |
| Output | Dashboards, per-project cost, projections | ~3 lines into the model's context |
| Multi-machine accuracy | Drifts — it cannot see the other machine | Accurate — the account already counted it |
| Subagent spend | Often missed | Included |
| Install footprint | A package and its dependencies | Zero dependencies, ~480 lines |
| Answers "what did I spend" | Very well | Not at all |
| Answers "spend less right now" | No | Yes |

**Use a tracker to understand your spending. Use terse to reduce it.** Running both is normal and they do not conflict.

The architectural disagreement is narrow but real: terse deliberately does not recount tokens locally, because a local recount drifts from the account the moment a second machine, a subagent, or another editor spends against the same limit. See [Usage Snapshot](Usage-Snapshot).

---

## terse vs claude-code-usage-limits

[claude-code-usage-limits](https://github.com/ridelink0/claude-code-usage-limits) is the closest relative — the same core idea, executed much more fully.

| | claude-code-usage-limits | terse |
| --- | --- | --- |
| Turns-remaining estimates from transcript history | Yes | No |
| Live panel | Yes | No |
| Codex and Antigravity support | Yes | No — Claude Code only |
| Injects directives into the model's context | Yes | Yes |
| Configuration surface | Large | Five keys |
| Source size | Substantial | ~480 lines |

From the terse README:

> Worth a look if you want the full instrument. `terse` is the one-file version of the same idea — one number, three tiers, nothing to read.

If you want estimates, panels, and multi-tool coverage, use it. If you want something you can read end to end before installing and then forget about, use terse.

---

## terse vs statusline usage widgets

A statusline segment showing your percentage sits in the same category as `/usage`: information for you, in your peripheral vision, requiring you to act.

You can have both, and terse's `--json` output is designed for it:

```bash
node scripts/cli.js status --json | jq -r '
  if .reading.ok then "\(.reading.binding.label) \(.reading.binding.usedPct|round)%" else "" end'
```

See [CLI Reference](CLI-Reference).

---

## terse vs context-compaction tools

Auto-compactors, context pruners, and history summarisers reduce the tokens carried *per request*.

terse reduces the *number and size of requests* — fewer exploratory searches, batched calls, smaller diffs, no opportunistic refactors. Different lever, different mechanism, fully compatible. terse never touches your context; it only appends.

---

## terse vs writing it in CLAUDE.md

You can put "be efficient with tokens" in your `CLAUDE.md`, and many people do. The differences are real:

| | CLAUDE.md instruction | terse |
| --- | --- | --- |
| Always in context | Yes — costs tokens on every turn, forever | Only above 50% |
| Carries the actual number | No | Yes — "78% used, resets in 1h 35m" |
| Escalates with pressure | No | Yes — three tiers |
| Knows about pace | No | Yes — "burning ahead of the clock by 30 points" |
| Stands down when fresh | No | Yes — silent below 50% |

A permanent "be efficient" instruction makes the model thrifty when there is no reason to be, and gives it nothing extra when there is. Conditional, quantified pressure is the entire point.

---

## When *not* to use terse

Genuinely:

- **You never hit your limits.** terse will be silent forever and you have installed nothing useful.
- **You want visibility, not behaviour change.** Use `/usage` or a tracker.
- **You need cost attribution** — per project, per client, per model. terse has no history and no reporting. Use a transcript tracker.
- **You are on an API-key setup without usage windows.** There is no snapshot to read, and terse stays quiet.
- **You want the model to also reduce scope under pressure.** terse explicitly instructs the opposite: *do the whole task, spend less doing it.*

---

## Related

- [Home](Home) — what terse is
- [Design Principles](Design-Principles) — why it is shaped this way
- [Usage Snapshot](Usage-Snapshot) — the account-snapshot argument in full
