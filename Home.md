<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/banner-home.png" alt="terse — three rules of decreasing length, the last one amber. The paragraph gets shorter, the task does not." width="100%">

<p>
  <a href="https://github.com/av/terse"><img src="https://img.shields.io/badge/Claude%20Code-plugin-d8863b?style=flat-square&labelColor=101014" alt="Claude Code plugin"></a>
  <a href="https://github.com/av/terse"><img src="https://img.shields.io/github/stars/av/terse?style=flat-square&color=d8863b&labelColor=101014" alt="GitHub stars"></a>
  <a href="https://github.com/av/terse/blob/main/LICENSE"><img src="https://img.shields.io/github/license/av/terse?style=flat-square&color=d8863b&labelColor=101014" alt="MIT licence"></a>
  <a href="https://github.com/av/terse"><img src="https://img.shields.io/badge/source-av%2Fterse-101014?style=flat-square&logo=github&logoColor=d8863b" alt="av/terse repository"></a>
  <a href="https://github.com/av/harbor"><img src="https://img.shields.io/badge/av-Harbor-101014?style=flat-square" alt="av/harbor"></a>
  <a href="https://discord.gg/8nDRphrhSF"><img src="https://img.shields.io/badge/Discord-Harbor-101014?style=flat-square&logo=discord&logoColor=d8863b" alt="Discord"></a>
</p>

# terse — Claude Code Usage Limit Plugin Wiki

**terse is a Claude Code plugin that tells the model how much of your 5-hour and weekly usage limit is left, phrased as instructions it can act on.** It injects a short `<budget>` block before your prompt once you cross 50% of the binding window, so Claude reads narrowly, batches tool calls, and lands the smallest correct diff instead of starting a six-file refactor with forty minutes of budget left.

```
/plugin marketplace add av/terse
/plugin install terse@terse
```

No configuration. Silent below 50%. MIT licensed. Repository: [av/terse](https://github.com/av/terse).

---

## What problem does terse solve?

Claude Code already knows your remaining usage budget — it draws `/usage` bars from a cached snapshot of your account. **That number is shown to you, not to the model.**

So Claude has no idea it is near a limit. It will:

- open a large multi-file refactor with minutes of budget left,
- read three directories to answer a one-line question,
- stop halfway through an edit when the window runs out.

Not because it weighed the cost. Because nobody told it there was one.

terse closes that gap. It reads the same snapshot `/usage` reads and puts the number in front of the model as a constraint on *how* to work — never on *what* was asked.

```
<budget>
5-hour limit 78% used, resets in 1h 35m.

- No exploratory search. If you cannot name the file, ask instead of hunting.
- Batch independent tool calls into one message. Do not re-read files already in context.
- Smallest correct diff. No opportunistic refactors, renames, or comment passes.

This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.
</budget>
```

> The scope of the work does not change. The spend on it does.

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-audience.png" alt="/usage draws a bar read by you, so you decide to slow down. terse writes a budget block read by the model, so it works tighter on its own." width="100%">

---

## Quick answers

| Question | Answer |
| --- | --- |
| **What is terse?** | A Claude Code plugin (a `UserPromptSubmit` + `PreToolUse` hook) that injects your remaining usage budget into the model's context as working directives. |
| **Does it save tokens?** | It reduces spend by changing model behaviour — narrower reads, batched calls, smaller diffs. It does not compress or truncate anything. |
| **Does it change what Claude builds?** | No. Every tier explicitly states the task scope is unchanged. |
| **When does it speak?** | Only past 50% used on the binding window. Below that, nothing is injected. |
| **Where does the number come from?** | `cachedUsageUtilization` in `~/.claude.json` — the same account snapshot `/usage` uses. See [Usage Snapshot](Usage-Snapshot). |
| **Does it send data anywhere?** | No. It makes no network requests. See [Security and Privacy](Security-and-Privacy). |
| **What does it cost?** | Free, MIT. Adds roughly 60–90 tokens per prompt, only above 50%. |
| **Requirements?** | Claude Code with plugin support, and Node.js on `PATH`. |

---

## The tier ladder

| Used | Level | What the model is asked to do |
| --- | --- | --- |
| below 50% | — | nothing injected |
| 50% | `watch` | narrow reads, answers instead of recaps |
| 75% | `tighten` | no exploratory search, batched calls, smallest diff |
| 90% | `land` | finish or checkpoint, start nothing new |

<img src="https://raw.githubusercontent.com/av/terse/main/assets/poster-tiers.png" alt="Tier ladder: below 50% silent, 50% watch, 75% tighten, 90% land." width="100%">

Full directive text and tuning: **[Budget Tiers](Budget-Tiers)**.

---

## Documentation index

**Getting started**
- [Installation](Installation) — install, verify, update, uninstall
- [Quick Start](Quick-Start) — first five minutes
- [CLI Reference](CLI-Reference) — `terse status`, `--json`

**Understanding it**
- [How It Works](How-It-Works) — hooks, data flow, the injection lifecycle
- [Budget Tiers](Budget-Tiers) — thresholds, directives, the binding window
- [Usage Snapshot](Usage-Snapshot) — where the number comes from, staleness, pace

**Configuring it**
- [Configuration](Configuration) — every key in `config.json`
- [Environment Variables](Environment-Variables) — `TERSE_OFF`, `TERSE_CONFIG`, `CLAUDE_CONFIG_DIR`
- [Tool Ceiling](Tool-Ceiling) — the opt-in hard stop

**Operating it**
- [Troubleshooting](Troubleshooting) — nothing appears, wrong numbers, stale snapshots
- [FAQ](FAQ) — short answers to common questions
- [Security and Privacy](Security-and-Privacy) — what it reads and what it never does
- [Comparison and Alternatives](Comparison-and-Alternatives) — vs `/usage`, ccusage, and others

**Contributing**
- [Architecture](Architecture) — file-by-file map of the source
- [Contributing](Contributing) — development, testing, conventions
- [Design Principles](Design-Principles) — why it is shaped this way
- [Brand and Assets](Brand-and-Assets) — mark, wordmark, palette

---

## Who terse is for

- **Claude Code Pro and Max subscribers** who hit the 5-hour or weekly limit mid-task.
- **Teams sharing an account**, where a second machine or a subagent silently spends the same budget.
- **Anyone running long agentic sessions** — orchestration, background agents, overnight work — where the model's own thrift is the only thing standing between you and a hard stop.

If you want dashboards, turn estimates and per-model breakdowns, see [Comparison and Alternatives](Comparison-and-Alternatives). terse is deliberately the one-number version.
