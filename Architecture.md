# Architecture

**terse is six files and no dependencies.** Each module has one job, and the boundaries between them are the boundaries you would draw if you were testing them: read, decide, render, route.

```
terse/
├── .claude-plugin/
│   ├── plugin.json         plugin manifest
│   └── marketplace.json    marketplace manifest
├── hooks/
│   └── hooks.json          hook registration
├── scripts/
│   ├── hook.js             entrypoint: stdin → route → stdout
│   ├── usage.js            read and normalise the account snapshot
│   ├── nudge.js            tier match → <budget> block
│   ├── config.js           defaults + user config + TERSE_OFF
│   └── cli.js              terse status
├── assets/                 logo, wordmark, posters
├── README.md
└── LICENSE                 MIT
```

| File | Lines | Responsibility |
| --- | --- | --- |
| `scripts/usage.js` | 134 | Snapshot I/O and normalisation |
| `scripts/hook.js` | 108 | Entrypoint and event routing |
| `scripts/nudge.js` | 79 | Tier matching and rendering |
| `scripts/cli.js` | 75 | Human and JSON diagnostics |
| `scripts/config.js` | 57 | Configuration resolution |
| `hooks/hooks.json` | 29 | Hook manifest |

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-architecture.png" alt="Each source file as a rule proportional to its line count, totalling 482 lines with zero dependencies." width="100%">

---

## Dependency graph

```
        hooks.json
            │ invokes
            ▼
         hook.js ──────┬──► config.js
            │          ├──► usage.js
            │          └──► nudge.js ──► usage.js (formatDuration)
            │
         cli.js ───────┴──► same three
```

`usage.js`, `nudge.js`, and `config.js` are pure library modules — no I/O beyond the two file reads, no `process.exit`, no stdout. Both entrypoints (`hook.js`, `cli.js`) compose the same three. That is why `terse status` shows exactly what the hook injects: it is the same call.

---

## `scripts/config.js`

Exports `load()`, `configFile()`, `disabled()`, `DEFAULTS`.

**Path resolution:** `TERSE_CONFIG` → `$XDG_CONFIG_HOME/terse/config.json` → `~/.config/terse/config.json`.

**Merge semantics** — the one asymmetry worth knowing:

```js
return {
  ...DEFAULTS,
  ...user,
  tiers: user.tiers || DEFAULTS.tiers,              // replace wholesale
  ceiling: { ...DEFAULTS.ceiling, ...(user.ceiling || {}) },  // shallow merge
};
```

`tiers` is an ordered ladder; merging it entry by entry would produce ladders nobody asked for. `ceiling` is a flat option bag, so `{ "ceiling": { "enabled": true } }` sensibly keeps the default `at` and `tools`.

A read or parse failure yields `{}` and therefore pure defaults. Silently — see [Design Principles](Design-Principles).

---

## `scripts/usage.js`

Exports `read()`, `formatDuration()`, `LABELS`, `SPANS`, and the time constants.

**`readSnapshot()`** tries `$CLAUDE_CONFIG_DIR/.claude.json` (default `~/.claude/.claude.json`) then `~/.claude.json`, returning the first that actually carries a `cachedUsageUtilization.utilization` object. It does not stop at the first file that merely exists — some installs leave a stub in the scoped directory.

**`readWindow(key, raw, now)`** normalises one window:

```js
remainingMs = max(0, resets_at − now)
elapsedPct  = clamp(0, 100, (span − remainingMs) / span × 100)
aheadOfPace = utilization − elapsedPct
```

Returns `null` for a missing window or a non-numeric `utilization`, which the caller filters out.

**`read(now)`** maps `SPANS` over the snapshot, filters nulls, and reduces to the binding window:

```js
const binding = windows.reduce((a, b) => (b.usedPct > a.usedPct ? b : a));
```

Highest used percentage wins — the window that will actually stop the work. Ties keep the earlier key, which orders `five_hour` first.

Failure is returned, not thrown: `{ ok: false, reason: 'no-snapshot' | 'no-windows' }`.

**`formatDuration(ms)`** renders `under a minute`, `35m`, `1h 35m`, `3d`, `3d 4h`. Days suppress minutes; the precision would be false.

---

## `scripts/nudge.js`

Exports `build()`, `tierFor()`, `DIRECTIVES`.

`DIRECTIVES` is a flat map of level → array of strings. Adding a tier level means adding a key here and referencing it from config.

**`tierFor(config, usedPct)`** walks the array in order and keeps the last match, so an ascending ladder yields the highest crossed tier. Returns `null` below the first threshold.

**`build(reading, config)`** returns `{ level, text }` or `null`. It returns `null` when the reading failed, when the snapshot is older than `silentAfterMinutes`, or when no tier matched. Those three are the whole silence policy, in one function.

The header is assembled from optional clauses joined by `, ` — window and used %, then `resets in`, then pace (only when above `paceSlackPoints`), then dollars (only when numeric), then age (only when above `staleAfterMinutes`).

---

## `scripts/hook.js`

The only file that touches stdin, stdout, and `process.exit`.

**`readStdin()`** accumulates until `end`, with a 2-second `setTimeout` fallback and `timer.unref?.()` so the timer never holds the process open. This matters: a hook invoked with nothing piped in must not hang your prompt.

**`eventName(payload, argv)`** prefers the `--event` flag from `hooks.json` and falls back to `hook_event_name` in the payload, defaulting to `UserPromptSubmit`.

**`onPrompt(cfg)`** — build the nudge, write it to stdout if non-null. That is the entire injection mechanism.

**`onPreTool(cfg, payload)`** — six guards, each an early return: ceiling disabled, tool not listed, reading failed, snapshot stale, below `ceiling.at`. Only past all of them does it emit the deny JSON. The guards are ordered cheapest-first, so the common case (ceiling disabled) costs one property access.

**`main()`** checks `TERSE_OFF` before anything else, then routes. The chain ends:

```js
main().catch(() => {
  // Silent by design. See the note at the top of the file.
  process.exit(0);
});
```

---

## `scripts/cli.js`

A thin diagnostic over the same three modules. It is the only place that prints errors and exits non-zero — deliberately, because the hook must never do either.

`status(cfg, asJson)` renders a fixed-width table with a local `pad()` helper (no dependency for something this small), then appends either the built nudge or `Injecting nothing. First tier is N%.`

`--json` emits `{ reading, nudge }` verbatim — the normalised internal state, not a reformatting of it. That is what makes it usable for statuslines and scripts. See [CLI Reference](CLI-Reference).

---

## `hooks/hooks.json`

```json
{
  "UserPromptSubmit": [{ "hooks": [{ "type": "command",
      "command": "node \"${CLAUDE_PLUGIN_ROOT}/scripts/hook.js\" --event UserPromptSubmit",
      "timeout": 5, "statusMessage": "Checking budget" }] }],
  "PreToolUse": [{ "matcher": ".*", "hooks": [{ "type": "command",
      "command": "node \"${CLAUDE_PLUGIN_ROOT}/scripts/hook.js\" --event PreToolUse",
      "timeout": 5 }] }]
}
```

`${CLAUDE_PLUGIN_ROOT}` is expanded by Claude Code, so the plugin works from any install location. The `--event` flag makes the routing explicit rather than payload-dependent. The 5-second timeout is a backstop for a script that normally finishes in milliseconds.

`PreToolUse` matches `.*` — every tool — and filters in JavaScript rather than in the matcher, so the tool list stays configurable at runtime rather than baked into the manifest.

---

## Extension points

| To change | Edit |
| --- | --- |
| Directive wording | `DIRECTIVES` in `nudge.js` |
| Add a tier level | `DIRECTIVES` key + reference it in config |
| Track a different window | `SPANS` and `LABELS` in `usage.js` |
| Change the block format | `build()` in `nudge.js` |
| Add a CLI command | the dispatch in `cli.js` `main()` |
| Add a hook event | `hooks.json` + a branch in `hook.js` `main()` |

---

## Testing

There is no test suite in 0.1.0. The modules are shaped for one — `read()` takes an injectable `now`, `build()` is pure over `(reading, config)`, and neither touches stdout. Contributions welcome: [Contributing](Contributing).

Manual verification meanwhile:

```bash
node scripts/cli.js status
echo '{"tiers":[{"at":0,"level":"land"}]}' > /tmp/t.json
TERSE_CONFIG=/tmp/t.json node scripts/cli.js status
echo '{"tool_name":"WebSearch"}' | node scripts/hook.js --event PreToolUse
TERSE_OFF=1 node scripts/hook.js --event UserPromptSubmit < /dev/null
```
