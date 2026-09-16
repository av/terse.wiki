# terse FAQ

Short answers first. Links go to the page with the full explanation.

---

## General

### What is terse?

**terse is a Claude Code plugin that shows the model how much of your usage budget is left, as instructions it can act on.** It reads the account usage snapshot Claude Code already caches and injects a short `<budget>` block before your prompt once you pass 50% of the binding window. See [Home](Home).

### Why does Claude Code need this? Doesn't it already know my usage?

**Claude Code knows, but the model does not.** The `/usage` bars are rendered for you, in the UI. That information never reaches the model's context, so Claude has no idea it is near a limit when it decides to read three directories or start a six-file refactor.

### Does terse reduce my token usage?

**Indirectly — by changing how the model works, not by compressing anything.** Narrower reads, batched tool calls, no exploratory search, and no opportunistic refactors all cost fewer tokens. terse does not truncate context, summarise history, or strip anything from your prompt.

### Does terse make Claude do less work?

**No.** Every injected block ends with: *"This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it."* The line exists specifically to stop a model from shrinking the deliverable when given a scarcity signal. See [Budget Tiers](Budget-Tiers).

### How many tokens does the block itself cost?

Roughly 60–90 tokens, and only above 50% of the binding window. Below that, nothing is injected — silence is the default precisely because a budget line on every prompt is itself a cost.

### Is terse free?

Yes. MIT licensed, no account, no telemetry, no paid tier. [Repository](https://github.com/av/terse).

---

## Installing

### How do I install terse?

```
/plugin marketplace add av/terse
/plugin install terse@terse
```

Full detail: [Installation](Installation).

### What do I need installed?

Claude Code with plugin support, and Node.js on `PATH`. No npm packages — terse has zero dependencies.

### Does it work on Windows?

Yes. It is plain Node.js with no shell-specific code. Paths are resolved with Node's `path` and `os` modules.

### Does it work with Claude Code in VS Code / JetBrains?

Yes, wherever Claude Code's plugin and hook system runs. The snapshot it reads is the same account cache regardless of front end.

### Do I need to configure anything?

No. The defaults — 50/75/90 tiers, ceiling off — are the intended configuration. See [Configuration](Configuration) only if you want to change them.

### How do I update it?

```
/plugin marketplace update terse
```

Your config at `~/.config/terse/config.json` is never touched by an update — it lives outside the plugin directory for exactly this reason.

---

## Behaviour

### When does terse start talking?

At 50% of the binding window by default. Below that it injects nothing.

### What is the "binding window"?

**Whichever usage window is furthest along** — the one that will actually stop you. terse tracks the 5-hour and weekly windows (plus per-model weekly windows when your plan has them) and mentions only the binding one. Reporting all of them when one is the constraint is noise.

### What exactly does the model see?

```
<budget>
5-hour limit 78% used, resets in 1h 35m.

- No exploratory search. If you cannot name the file, ask instead of hunting.
- Batch independent tool calls into one message. Do not re-read files already in context.
- Smallest correct diff. No opportunistic refactors, renames, or comment passes.

This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.
</budget>
```

See it for yourself: `node scripts/cli.js status`.

### What are the three tiers?

| Used | Level | Asks for |
| --- | --- | --- |
| 50% | `watch` | narrow reads, answers instead of recaps |
| 75% | `tighten` | no exploratory search, batched calls, smallest diff |
| 90% | `land` | finish or checkpoint, start nothing new |

Full text: [Budget Tiers](Budget-Tiers).

### Can I change the thresholds?

Yes — `tiers` in `~/.config/terse/config.json`. Note that setting it **replaces** the default array, so list every tier you want. See [Configuration](Configuration).

### Can I change the wording of the directives?

Not via config in 0.1.0. Fork and edit `DIRECTIVES` in `scripts/nudge.js`, or [open an issue](https://github.com/av/terse/issues).

### Does terse block anything?

**Only if you enable the ceiling.** By default terse never blocks a tool call — it talks. With `ceiling.enabled: true`, `WebSearch`, `WebFetch`, and `Task` are denied past 95% of the binding window, with a readable reason. See [Tool Ceiling](Tool-Ceiling).

### Does terse work with subagents and background tasks?

The nudge is injected on `UserPromptSubmit`, so it lands on your prompts. A subagent's own turns do not get their own injection — but because the numbers come from the account rather than a local transcript, **subagent spend is already reflected** in what terse reports. If subagent fan-out is your main cost, the [Tool Ceiling](Tool-Ceiling) on `Task` is the direct control.

### Why did it mention the weekly window instead of the 5-hour one?

Because the weekly window was further along. terse always quotes the highest-used window — the one that will bite first. It is a common surprise and it is correct.

---

## Data and privacy

### What files does terse read?

Two: `~/.claude.json` (or the `CLAUDE_CONFIG_DIR` equivalent) for the usage snapshot, and `~/.config/terse/config.json` for your settings. That is all.

### Does terse send my data anywhere?

**No.** It makes no network requests of any kind. There is no telemetry, no analytics, no crash reporting, and no credential use. See [Security and Privacy](Security-and-Privacy).

### Does terse read my code or my prompts?

No. It reads the hook payload from stdin only to determine the event name and, for the ceiling, the tool name. It never inspects prompt text or file contents.

### Does terse write anything to disk?

No. No cache, no log, no state file. Every run is a fresh read.

---

## Accuracy

### Are the numbers accurate?

They are exactly the numbers your account reported to Claude Code, as of the last refresh — the same source `/usage` draws from. terse does no arithmetic on the percentage itself.

### Why not count tokens from my session transcripts?

Because a local recount drifts from the account the moment a second machine, a subagent, or another editor spends against the same limit. The account is the only thing that knows what you actually have left. See [Usage Snapshot](Usage-Snapshot).

### What happens if the snapshot is stale?

| Age | Behaviour |
| --- | --- |
| under 45 min | injected normally |
| 45 min – 6 h | injected, with the age stated in the header |
| over 6 h | nothing is injected |

Both thresholds are configurable. The principle: acting on a stale number is worse than acting on none.

### Who refreshes the snapshot?

Claude Code, not terse. If you have not run an interactive session on a machine for a while, its copy is old — and terse will stay quiet rather than quote a stale percentage at the model.

---

## Operating

### How do I turn it off for one session?

```bash
TERSE_OFF=1 claude
```

### How do I turn it off permanently without uninstalling?

```json
{ "tiers": [{ "at": 101, "level": "watch" }] }
```

### How do I uninstall it?

```
/plugin uninstall terse@terse
```

Then optionally `rm -rf ~/.config/terse`. terse leaves nothing else behind.

### Nothing is being injected — what do I check?

Run `node scripts/cli.js status`. It tells you the snapshot age, the binding window, the resolved config path, and whether anything would be injected. Full checklist: [Troubleshooting](Troubleshooting).

### Can terse break my session?

It is built so it cannot. Every failure path exits 0 with no output, the hook has a 5-second timeout, and the ceiling fails open. A bug in terse can cost you tokens; it should never stop you working.

### Will it slow down my prompts?

One small file read per prompt — milliseconds in practice, with a 5-second hard timeout as a backstop.

---

## Comparison

### How is this different from `/usage`?

`/usage` draws bars **for you**. terse writes directives **for the model**. Different audiences, same underlying number.

### How is this different from ccusage or other usage trackers?

Those are dashboards: they parse transcripts and show you cost breakdowns, burn rates, and projections. terse shows you nothing — it changes the model's behaviour instead. They are complementary. See [Comparison and Alternatives](Comparison-and-Alternatives).

### What about claude-code-usage-limits?

[claude-code-usage-limits](https://github.com/ridelink0/claude-code-usage-limits) does far more — turns-remaining estimates from transcript history, a live panel, Codex and Antigravity support. Worth a look if you want the full instrument. terse is the one-file version of the same idea: one number, three tiers, nothing to read.

---

## Contributing

### Can I contribute?

Yes. It is about 480 lines of dependency-free JavaScript with no build step. See [Contributing](Contributing).

### Where do I report a bug?

[github.com/av/terse/issues](https://github.com/av/terse/issues). Include `node --version`, your OS, and `node scripts/cli.js status --json` with dollar figures redacted.

### What licence is it under?

MIT.
