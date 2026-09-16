# Design Principles

Why terse is shaped the way it is. These are the decisions that would be easy to reverse without noticing, and expensive to have reversed.

---

## 1. The model is the audience

Claude Code already shows you your usage. Adding a seventh place to read the same bar helps nobody.

The gap is that **the number never reaches the model**. So terse writes for the model: not "78%", but *"no exploratory search; if you cannot name the file, ask instead of hunting."* A percentage is not actionable. A directive is.

Everything user-facing in terse — `terse status`, this wiki — exists to let you audit what the model is being told, not to inform you of your usage.

---

## 2. Constrain the method, never the scope

Every injected block ends with the same line:

> This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.

This is the load-bearing sentence. A model given a scarcity signal will, left to itself, shrink the *deliverable* — answer two of three questions, stop early, call a partial result done. That is the failure mode that would make terse worse than nothing.

So the two axes are separated explicitly and repeated at every tier. **How** you work is constrained. **What** you deliver is not.

---

## 3. Silence is the default

Below 50% nothing is injected. The comment in `config.js` is the whole argument:

> Below the first threshold nothing is injected. Silence is the default because a budget line on every prompt is itself a cost.

A tool that adds 80 tokens to every prompt in order to save tokens has to justify itself. Restricting it to the half of the window where the pressure is real is that justification.

The same principle produces the `silentAfterMinutes` rule, the `paceSlackPoints` gate (spending *slower* than the clock is never mentioned), and the decision to quote only the binding window.

---

## 4. The account is the source of truth

terse deliberately does not recount tokens from session transcripts, and this is the decision it would be most tempting to reverse.

A local recount drifts from the account the moment a second machine, a subagent, or another editor spends against the same limit. Claude Code already asks the account endpoint and caches the answer. terse reads that cache rather than maintaining a competing one.

The cost is freshness — the snapshot is only as fresh as your last interactive request on this machine. terse pays that cost with silence rather than with a guess. **It is never confidently wrong.**

See [Usage Snapshot](Usage-Snapshot).

---

## 5. Acting on a stale number is worse than acting on none

Directly from the source:

> Older than this and we say nothing: acting on a stale number is worse than acting on none.

Past six hours, the snapshot predates at least one full 5-hour window. Quoting it would be actively misleading, and a model that believes it has 40% left when it has 4% will make worse decisions than one told nothing at all.

Between 45 minutes and six hours terse still speaks, but attaches the age to the header so the model can discount it. Three states — fresh, caveated, silent — rather than a binary.

---

## 6. Every failure is silent

> Every failure path here is silent: a usage nudge is never worth breaking a prompt over, so anything unexpected exits 0 with no output.

Unreadable snapshot, malformed config, missing stdin, uncaught exception — all exit 0 with nothing printed. The hook has a 5-second timeout as a final backstop.

This has a real cost: **a misconfiguration is indistinguishable from being under 50%.** That is why `terse status` exists, and why it is the first line of every troubleshooting path. The trade is deliberate — a diagnostic you run on purpose is better than a warning that interrupts a prompt.

---

## 7. A hook that blocks is a bigger promise than a hook that talks

The tool ceiling is off by default:

> Deny expensive tool calls past this percentage. Off by default - a hook that blocks work is a bigger promise than a hook that talks.

Advice that misfires wastes a few tokens. Enforcement that misfires stops you working. Those are not the same risk, and they should not share a default.

When enabled, the ceiling still **fails open** at every step: no snapshot, stale snapshot, or any error allows the call through. And it denies with a *reason the model can read*, because a bare denial invites a retry loop while an explained one produces adaptation.

See [Tool Ceiling](Tool-Ceiling).

---

## 8. One number, not a dashboard

The snapshot can hold four windows. terse quotes exactly one — the binding window, whichever is furthest along.

Listing three windows when one of them is the constraint is noise, and noise costs tokens too. The model does not need a report. It needs to know which wall it is walking toward and how far away it is.

`terse status` shows you all of them, because you are a different audience with different bandwidth.

---

## 9. Elapsed is the column that makes a percentage mean something

78% used 68% into the window is ordinary. 78% used 20% in is a window that will not last the afternoon.

Reporting utilisation without pace hands the model a number it cannot interpret. terse derives elapsed percentage from `resets_at` and the known window span, and says *"burning ahead of the clock by 58 points"* when the difference exceeds the slack.

This is the single largest piece of value terse adds over the raw snapshot.

---

## 10. Configuration lives outside the plugin

`~/.config/terse/config.json`, not a file inside the plugin directory:

> Config lives outside the plugin so a plugin update never overwrites it.

Five keys, every one optional, the file itself optional. The defaults are the intended configuration; the keys exist because 50/75/90 is a judgement call, not a law.

---

## 11. Small enough to read before installing

Roughly 480 lines across six files, zero dependencies, no build step, no `package.json`, no lockfile.

Hooks run arbitrary commands on your machine. The most honest security posture for a tool with that privilege is to be small enough that reading it end to end before installing is realistic. That constraint is a feature, and it is why turns-remaining estimation, panels, and multi-tool support live in [other projects](Comparison-and-Alternatives) rather than here.

---

## Related

- [How It Works](How-It-Works) — the mechanics these principles produce
- [Architecture](Architecture) — file-by-file map
- [Comparison and Alternatives](Comparison-and-Alternatives) — what the other trade-offs look like
