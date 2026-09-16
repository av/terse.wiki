# Budget Tiers and Directives

**terse has three tiers. Below 50% it says nothing; at 50% it asks for narrower reads, at 75% for no exploratory search and the smallest diff, at 90% to finish or checkpoint and start nothing new.**

The tier is chosen by the **binding window** — whichever usage window is furthest along. Tiers are evaluated in order, and the highest one you have crossed wins.

---

## The ladder

| Used | Level | Intent |
| --- | --- | --- |
| below 50% | — | silent |
| 50% | `watch` | spend attention, not breadth |
| 75% | `tighten` | stop searching, start converging |
| 90% | `land` | close what is open, open nothing new |

<img src="https://raw.githubusercontent.com/av/terse/main/assets/poster-tiers.png" alt="Tier ladder: below 50% silent — nothing injected at all; 50% watch — narrow reads, answers instead of recaps; 75% tighten — no exploring, batched calls, smallest diff; 90% land — finish or checkpoint, start nothing new." width="100%">

---

## `watch` — from 50%

> - Read narrowly: target files and symbols you can name, not whole trees.
> - Answer in conclusions. Skip recaps, option surveys, and restating the request.

**What it changes.** The cheapest waste in an agentic session is breadth: globbing a directory when one path was known, and prose that restates the question before answering it. `watch` removes both without touching the work itself.

**What it does not change.** Nothing about depth, thoroughness, or scope. The model still does the whole task.

---

## `tighten` — from 75%

> - No exploratory search. If you cannot name the file, ask instead of hunting.
> - Batch independent tool calls into one message. Do not re-read files already in context.
> - Smallest correct diff. No opportunistic refactors, renames, or comment passes.

**What it changes.** Three of the most expensive agent habits:

1. **Exploratory search** — repeated greps narrowing on a file. At 75%, asking you one question is cheaper than ten searches.
2. **Serial tool calls** — independent reads issued one per turn, each paying full context. Batching collapses them.
3. **Opportunistic scope creep** — the rename, the tidy-up, the comment pass nobody asked for. Real work, wrong moment.

**The likely side effect.** You will get asked more direct questions at this tier. That is the trade being made deliberately.

---

## `land` — from 90%

> - Finish or checkpoint. Land the smallest change that works, then stop.
> - Do not open new threads of work, spawn subagents, or start anything you cannot close.
> - If the task cannot finish in the remaining budget, say so now and write down where it stands.

**What it changes.** At 90% the realistic question is no longer how to be efficient, it is whether this session ends with working code or with a half-applied edit. `land` biases hard toward a clean stopping point, and — importantly — toward *telling you* when the remaining budget cannot cover the task.

The third line is the one that matters most in practice. A model that says "this needs another hour and here is exactly where I stopped" is worth far more than one that runs out mid-edit.

---

## The header above the directives

Every block opens with a single sentence built from the binding window:

```
5-hour limit 78% used, resets in 1h 35m.
```

Clauses are appended when they apply:

| Clause | Appears when |
| --- | --- |
| `resets in 1h 35m` | `resets_at` is present and parseable |
| `burning ahead of the clock by 30 points` | used % exceeds elapsed % by more than `paceSlackPoints` (default 10) |
| `$12.40 left` | the snapshot carries a numeric `remaining_dollars` |
| `snapshot 1h 10m old` | the snapshot is older than `staleAfterMinutes` (default 45) |

A full example at the `tighten` tier, running ahead of pace, on a stale snapshot:

```
<budget>
5-hour limit 78% used, resets in 1h 35m, burning ahead of the clock by 28 points, snapshot 1h 10m old.

- No exploratory search. If you cannot name the file, ask instead of hunting.
- Batch independent tool calls into one message. Do not re-read files already in context.
- Smallest correct diff. No opportunistic refactors, renames, or comment passes.

This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.
</budget>
```

---

## The scope guard

The last line is identical at every tier:

> This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.

This is not filler. Without it, a model given a scarcity signal tends to also shrink the *deliverable* — answering two of three questions, or stopping early and calling it done. The line separates the two axes explicitly: **how** you work is constrained, **what** you deliver is not.

---

## Customising tiers

Tiers live in `~/.config/terse/config.json`. **Setting `tiers` replaces the default array entirely** — it is not merged per-entry, so list every tier you want.

**Start earlier, three steps:**

```json
{
  "tiers": [
    { "at": 35, "level": "watch" },
    { "at": 60, "level": "tighten" },
    { "at": 80, "level": "land" }
  ]
}
```

**Only ever hard-land — silence until 85%:**

```json
{ "tiers": [{ "at": 85, "level": "land" }] }
```

**Skip `watch`, go straight to tightening:**

```json
{
  "tiers": [
    { "at": 55, "level": "tighten" },
    { "at": 88, "level": "land" }
  ]
}
```

**Disable injection entirely without uninstalling:**

```json
{ "tiers": [{ "at": 101, "level": "watch" }] }
```

Notes:

- `at` is a percentage of the binding window, `0`–`100`.
- `level` must be one of `watch`, `tighten`, `land`. An unknown level renders a header with no directives under it — harmless, but not useful.
- Order the array ascending. terse walks it in order and keeps the last match.
- Custom directive text is not configurable in 0.1.0. See [Configuration](Configuration) for the workaround.

---

## Testing a tier without waiting for it

```bash
echo '{"tiers":[{"at":0,"level":"land"}]}' > /tmp/terse-test.json
TERSE_CONFIG=/tmp/terse-test.json node scripts/cli.js status
```

Swap `land` for `watch` or `tighten` to read each block. Your real config is untouched.

---

## Related

- [Configuration](Configuration) — every key, including `paceSlackPoints` and staleness
- [Tool Ceiling](Tool-Ceiling) — the hard stop above the `land` tier
- [How It Works](How-It-Works) — how the binding window is chosen
