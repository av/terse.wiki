# Configuring terse

**terse reads `~/.config/terse/config.json`. Every key is optional; the file itself is optional.** Configuration lives outside the plugin directory so a plugin update can never overwrite it.

---

## Where the config file lives

Resolved in this order:

1. `$TERSE_CONFIG` — an explicit path, if set
2. `$XDG_CONFIG_HOME/terse/config.json`, if `XDG_CONFIG_HOME` is set
3. `~/.config/terse/config.json` — the default

Confirm which path is in effect:

```bash
node scripts/cli.js status
```

```
  Config    /home/you/.config/terse/config.json
```

If the file does not exist, is unreadable, or is malformed JSON, terse silently uses defaults. It will not warn you. Validate with `node -e "JSON.parse(require('fs').readFileSync(process.argv[1]))" ~/.config/terse/config.json` if a change seems to have no effect.

---

## Full default configuration

```json
{
  "tiers": [
    { "at": 50, "level": "watch" },
    { "at": 75, "level": "tighten" },
    { "at": 90, "level": "land" }
  ],
  "staleAfterMinutes": 45,
  "silentAfterMinutes": 360,
  "paceSlackPoints": 10,
  "ceiling": {
    "enabled": false,
    "at": 95,
    "tools": ["WebSearch", "WebFetch", "Task"]
  }
}
```

Write only the keys you want to change. Anything absent falls back to the value above.

---

## Key reference

### `tiers`

**Type:** array of `{ at: number, level: string }` · **Default:** 50/75/90

The thresholds at which terse starts speaking and what it asks for. `at` is a percentage of the binding window; `level` is one of `watch`, `tighten`, `land`.

**This key replaces the default array wholesale** — it is not merged entry by entry. List every tier you want.

```json
{ "tiers": [{ "at": 40, "level": "watch" }, { "at": 70, "level": "tighten" }, { "at": 88, "level": "land" }] }
```

Full directive text and tuning recipes: [Budget Tiers](Budget-Tiers).

---

### `staleAfterMinutes`

**Type:** number · **Default:** `45`

Past this age, the snapshot's age is stated in the nudge header:

```
5-hour limit 78% used, resets in 1h 35m, snapshot 1h 10m old.
```

terse still injects — it just tells the model the number has drift on it, so the model can weigh it accordingly.

Lower it (say `20`) if you switch machines often and want the caveat to appear sooner. Raise it if the extra clause is noise for a single-machine workflow.

---

### `silentAfterMinutes`

**Type:** number · **Default:** `360` (6 hours)

Past this age, **nothing is injected at all**.

> Acting on a stale number is worse than acting on none.

A snapshot six hours old predates at least one full 5-hour window; quoting it at the model would be actively misleading. This also governs the [tool ceiling](Tool-Ceiling) — an expired snapshot never denies a tool call.

Set it lower for shared accounts where budget moves without you. Setting it very high is not advised: you are choosing to feed the model numbers you know are wrong.

---

### `paceSlackPoints`

**Type:** number · **Default:** `10`

How far ahead of the clock spending must run before the header calls it out.

With the default, 60% used at 30% elapsed (+30) triggers `burning ahead of the clock by 30 points`; 60% used at 55% elapsed (+5) does not.

- **Lower (≈5)** — more sensitive; useful in long sessions where early drift matters.
- **Higher (≈25)** — only flags genuinely alarming burn.

Negative pace — spending *slower* than the clock — is never mentioned. terse does not congratulate you.

---

### `ceiling`

**Type:** object · **Default:** `{ "enabled": false, "at": 95, "tools": ["WebSearch", "WebFetch", "Task"] }`

The opt-in hard stop. Unlike `tiers`, this object **is** shallow-merged with the defaults, so you can set one field:

```json
{ "ceiling": { "enabled": true } }
```

| Field | Meaning |
| --- | --- |
| `enabled` | Master switch. `false` makes the `PreToolUse` hook a no-op. |
| `at` | Percentage of the binding window past which the listed tools are denied. |
| `tools` | Exact tool names to deny. Matched by exact string, case-sensitive. |

Full behaviour, tool-name reference, and caveats: **[Tool Ceiling](Tool-Ceiling)**.

---

## Recipes

**Conservative — speak early, block nothing**

```json
{
  "tiers": [
    { "at": 35, "level": "watch" },
    { "at": 60, "level": "tighten" },
    { "at": 80, "level": "land" }
  ],
  "paceSlackPoints": 5
}
```

**Minimal — silence until it is nearly over**

```json
{ "tiers": [{ "at": 85, "level": "land" }] }
```

**Strict — nudge and enforce**

```json
{
  "tiers": [
    { "at": 50, "level": "watch" },
    { "at": 70, "level": "tighten" },
    { "at": 85, "level": "land" }
  ],
  "ceiling": { "enabled": true, "at": 92, "tools": ["WebSearch", "WebFetch", "Task", "Glob", "Grep"] }
}
```

**Shared account — distrust the snapshot sooner**

```json
{ "staleAfterMinutes": 15, "silentAfterMinutes": 90 }
```

**Off, without uninstalling**

```json
{ "tiers": [{ "at": 101, "level": "watch" }] }
```

---

## Applying changes

There is nothing to restart. `config.load()` runs on every hook invocation, so the next prompt picks up the new file. Verify with:

```bash
node scripts/cli.js status
```

---

## What is not configurable in 0.1.0

| Not configurable | Workaround |
| --- | --- |
| Directive wording | Fork and edit `DIRECTIVES` in `scripts/nudge.js` |
| The `<budget>` tag name | Same file, `build()` |
| Which windows are considered | `SPANS` / `LABELS` in `scripts/usage.js` |
| Per-project configuration | Set `TERSE_CONFIG` per shell/project |
| Disabling the pace clause | Set `paceSlackPoints` to `101` |

If you want one of these as a real config key, open an [issue](https://github.com/av/terse/issues) — the shape of the file is deliberately small, but not closed.

---

## Related

- [Environment Variables](Environment-Variables) — `TERSE_OFF`, `TERSE_CONFIG`, `CLAUDE_CONFIG_DIR`
- [Budget Tiers](Budget-Tiers)
- [Tool Ceiling](Tool-Ceiling)
- [Troubleshooting](Troubleshooting)
