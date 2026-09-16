# Security and Privacy

**terse makes no network requests, reads two files, and writes nothing to disk.** It has zero dependencies, needs no credentials, and collects no telemetry.

---

## What it reads

| File | Why | When |
| --- | --- | --- |
| `~/.claude.json` (or `$CLAUDE_CONFIG_DIR/.claude.json`) | The `cachedUsageUtilization` block — your usage percentages and reset times | Once per hook invocation |
| `~/.config/terse/config.json` (or `$TERSE_CONFIG`) | Your settings | Once per hook invocation |

Both are read with `fs.readFileSync`, parsed, and discarded. Only the `cachedUsageUtilization` key of the account file is touched; nothing else in it is inspected, retained, or logged.

It also reads the **hook payload on stdin**, and uses exactly two fields:

- `hook_event_name` — to route between the two hooks (and only when the `--event` flag is absent)
- `tool_name` — to check against the ceiling's tool list

Prompt text, tool inputs, file contents, and everything else in the payload are ignored.

## What it writes

**Nothing to disk.** No cache, no log file, no state directory, no lock file.

The only output is to stdout:

- On `UserPromptSubmit`: the `<budget>` block, which Claude Code appends to the model's context for that turn.
- On `PreToolUse`, only with the ceiling enabled: a small JSON deny decision.

Both are visible to you at any time via `node scripts/cli.js status`.

## What it sends

**Nothing.** There is no `fetch`, no `http`, no `https`, no `net`, no child process that could make a request. Verify it yourself:

```bash
grep -rnE "require\('(https?|net|dgram|child_process)'\)|fetch\(" scripts/
```

No output. The full `require` surface is `fs`, `os`, and `path`.

---

## Supply chain

**Zero dependencies.** There is no `package.json`, no `node_modules`, no lockfile, and nothing is fetched at install time. The plugin is six JavaScript files and a hook manifest, all readable in a sitting:

| File | Lines |
| --- | --- |
| `scripts/usage.js` | 134 |
| `scripts/hook.js` | 108 |
| `scripts/nudge.js` | 79 |
| `scripts/cli.js` | 75 |
| `scripts/config.js` | 57 |
| `hooks/hooks.json` | 29 |

Roughly 480 lines total. Reading the whole thing before installing is a realistic option, and encouraged.

---

## What the hooks can do

It is worth being precise about the privileges involved, since hooks run arbitrary commands on your machine.

**`UserPromptSubmit`** — terse writes text to stdout, which is appended to the model's context. It cannot modify or block your prompt. The worst-case failure is irrelevant text in one turn's context.

**`PreToolUse`** — terse can emit a `deny` decision, and only for tool names you listed in `ceiling.tools`, only when `ceiling.enabled` is `true`, and only above `ceiling.at`. It **cannot** approve a call that would otherwise require permission, cannot alter tool inputs, and cannot invoke tools itself. The worst-case failure is a tool being blocked when you did not want it to be — recoverable by setting `ceiling.enabled: false` or `TERSE_OFF=1`.

Neither hook executes shell commands, spawns processes, or touches your repository.

---

## Failure behaviour is a security property

Every failure path exits 0 with no output:

- Unreadable or malformed `~/.claude.json` → treated as no snapshot
- Unreadable or malformed config → defaults
- No stdin → a 2-second timer resolves the read; the prompt never hangs
- Any uncaught exception → `.catch(() => process.exit(0))`
- A 5-second hook timeout in `hooks.json` as a final backstop

The ceiling in particular **fails open**: no snapshot, a stale snapshot, or any error results in the tool call being allowed. terse will never block your work because it is confused.

---

## Sensitive data in output

The `<budget>` block can contain a dollar figure when your account snapshot carries a numeric `remaining_dollars`:

```
5-hour limit 78% used, resets in 1h 35m, $12.40 left.
```

That value goes into your own model context, the same place your prompt goes. It is not transmitted anywhere else. Note this before pasting `node scripts/cli.js status --json` output into a public issue — redact dollar figures.

---

## Reviewing before you install

Reasonable, and easy:

```bash
git clone https://github.com/av/terse.git
cd terse
grep -rn "require(" scripts/          # fs, os, path only
cat hooks/hooks.json                  # exactly two hooks
wc -l scripts/*.js                    # ~450 lines
```

Then install from your local clone rather than the marketplace:

```
/plugin marketplace add /path/to/your/clone
/plugin install terse@terse
```

This pins you to a commit you have read. Updates then happen only when you `git pull`.

---

## Reporting a security issue

Open an issue at [github.com/av/terse/issues](https://github.com/av/terse/issues), or contact the maintainer via [github.com/av](https://github.com/av) for anything you would rather not disclose publicly.

Given the surface — two file reads, no network, no writes — the realistic risk classes are narrow: a crafted `~/.claude.json` causing unexpected behaviour, or the ceiling failing closed in some path. Both are worth reporting.

---

## Licence

MIT. See [LICENSE](https://github.com/av/terse/blob/main/LICENSE).
