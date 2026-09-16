# Environment Variables

terse reads four environment variables. Two are its own, two belong to Claude Code and XDG but change where terse looks.

| Variable | Owner | Effect |
| --- | --- | --- |
| `TERSE_OFF` | terse | `1` or `true` disables everything for the process |
| `TERSE_CONFIG` | terse | Absolute path to a config file, overriding the default location |
| `CLAUDE_CONFIG_DIR` | Claude Code | Changes where terse looks for the usage snapshot |
| `XDG_CONFIG_HOME` | XDG spec | Changes the config directory base |

---

## `TERSE_OFF`

**Disables terse entirely for the current process.** Accepted values: `1` or `true`. Anything else — including `0`, `false`, `no`, or empty — leaves terse enabled.

```bash
TERSE_OFF=1 claude
```

The check runs first in `main()`, before stdin is read, before config is loaded, before any file is touched. Both hooks return immediately.

**When to use it**

- A session where the budget genuinely is not the point — a demo, a recording, a one-off deep exploration you have already decided to pay for.
- Debugging: confirming a behaviour is or is not caused by terse.
- CI or scripted runs where injected context would perturb a comparison.

**Shell-wide for a session:**

```bash
export TERSE_OFF=1
```

Do not put this in your shell profile — that is what uninstalling is for.

---

## `TERSE_CONFIG`

**An explicit path to a config file**, taking precedence over `XDG_CONFIG_HOME` and `~/.config/terse/config.json`.

```bash
TERSE_CONFIG=/path/to/strict.json claude
```

**When to use it**

*Per-project thresholds* — a repo where sessions run long:

```bash
# in the project's .envrc, or a shell wrapper
export TERSE_CONFIG="$PWD/.terse.json"
```

*Testing a tier without touching your real config:*

```bash
echo '{"tiers":[{"at":0,"level":"land"}]}' > /tmp/terse-test.json
TERSE_CONFIG=/tmp/terse-test.json node scripts/cli.js status
```

If the path does not exist or contains invalid JSON, terse falls back to defaults **silently**. Verify with `node scripts/cli.js status`, which prints the resolved config path.

---

## `CLAUDE_CONFIG_DIR`

Set by you for Claude Code; terse honours it when locating the usage snapshot. It looks in two places, in order:

1. `$CLAUDE_CONFIG_DIR/.claude.json` (or `~/.claude/.claude.json` when unset)
2. `~/.claude.json`

**The first file that actually contains a `cachedUsageUtilization` block wins.** Some installs leave a stub in the scoped directory, so terse does not stop at the first file that merely exists.

`node scripts/cli.js status` prints which file it read:

```
  Snapshot  5m old, from /home/you/.claude.json
```

If that is not the file your active Claude Code writes to, `CLAUDE_CONFIG_DIR` is the reason. See [Usage Snapshot](Usage-Snapshot).

---

## `XDG_CONFIG_HOME`

Standard XDG base-directory variable. When set, the config path becomes `$XDG_CONFIG_HOME/terse/config.json` instead of `~/.config/terse/config.json`. `TERSE_CONFIG` still overrides it.

---

## Variables terse does **not** read

For clarity, since these often come up:

- No `ANTHROPIC_API_KEY` — terse makes no API calls and needs no credentials.
- No proxy variables — no network access at all.
- No `NODE_ENV`, no debug flag, no log level. There is no logging.

See [Security and Privacy](Security-and-Privacy).

---

## Precedence summary

**Config file:**

```
TERSE_CONFIG  >  XDG_CONFIG_HOME/terse/config.json  >  ~/.config/terse/config.json
```

**Usage snapshot:**

```
CLAUDE_CONFIG_DIR/.claude.json (if it has a snapshot)  >  ~/.claude.json
```

**Master switch:** `TERSE_OFF` beats everything.
