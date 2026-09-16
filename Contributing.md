# Contributing to terse

terse is roughly 480 lines of dependency-free JavaScript with no build step. Clone it and it runs.

Repository: [github.com/av/terse](https://github.com/av/terse) · Issues: [github.com/av/terse/issues](https://github.com/av/terse/issues) · Licence: MIT

---

## Development setup

```bash
git clone https://github.com/av/terse.git
cd terse
node scripts/cli.js status
```

That is the whole setup. No `npm install` — there is no `package.json`, no dependencies, no lockfile, and nothing to build.

To run your working copy inside Claude Code:

```
/plugin marketplace add /absolute/path/to/your/clone
/plugin install terse@terse
```

`${CLAUDE_PLUGIN_ROOT}` resolves to your clone, so edits take effect on the next prompt. There is nothing to reload — config and snapshot are re-read on every invocation.

---

## Manual test matrix

There is no automated suite yet (see below). Before opening a PR, walk this:

**Status output, real config**

```bash
node scripts/cli.js status
node scripts/cli.js status --json
```

**Each tier, forced**

```bash
for level in watch tighten land; do
  echo "{\"tiers\":[{\"at\":0,\"level\":\"$level\"}]}" > /tmp/t.json
  echo "--- $level ---"
  TERSE_CONFIG=/tmp/t.json node scripts/cli.js status
done
```

**Below threshold**

```bash
echo '{"tiers":[{"at":101,"level":"watch"}]}' > /tmp/t.json
TERSE_CONFIG=/tmp/t.json node scripts/cli.js status   # "Injecting nothing. First tier is 101%."
```

**The hook itself**

```bash
echo '{"hook_event_name":"UserPromptSubmit"}' | node scripts/hook.js --event UserPromptSubmit
echo '{}' | node scripts/hook.js --event UserPromptSubmit
node scripts/hook.js --event UserPromptSubmit < /dev/null    # must not hang
TERSE_OFF=1 node scripts/hook.js --event UserPromptSubmit < /dev/null   # no output
```

**The ceiling**

```bash
echo '{"ceiling":{"enabled":true,"at":0}}' > /tmp/t.json
echo '{"tool_name":"WebSearch"}' | TERSE_CONFIG=/tmp/t.json node scripts/hook.js --event PreToolUse
echo '{"tool_name":"Read"}'      | TERSE_CONFIG=/tmp/t.json node scripts/hook.js --event PreToolUse  # empty
```

**Failure paths — all must exit 0 with no output**

```bash
echo 'not json' > /tmp/bad.json
TERSE_CONFIG=/tmp/bad.json node scripts/hook.js --event UserPromptSubmit < /dev/null; echo "exit=$?"
echo 'garbage' | node scripts/hook.js --event UserPromptSubmit; echo "exit=$?"
```

---

## Where a change belongs

| Change | File |
| --- | --- |
| Directive wording, tier levels, block format | `scripts/nudge.js` |
| Windows tracked, snapshot parsing, pace maths | `scripts/usage.js` |
| Config keys, defaults, path resolution | `scripts/config.js` |
| stdin/stdout, event routing, ceiling guards | `scripts/hook.js` |
| `terse status` output, new commands | `scripts/cli.js` |
| Hook events, timeouts, matchers | `hooks/hooks.json` |

See [Architecture](Architecture) for the full map.

---

## Conventions

**Style.** CommonJS, `'use strict'` at the top of every file, two-space indent, single quotes, semicolons. Match what is there — there is no linter to argue with.

**Comments explain *why*, not *what*.** The existing comments are the model:

```js
// Config lives outside the plugin so a plugin update never overwrites it.
```

```js
// The binding window is whichever is closest to stopping the work. Nothing
// else is worth mentioning to the model - it is the one that will bite.
```

If a comment restates the line below it, delete it.

**No dependencies.** This is a hard constraint, not a preference. Hooks run arbitrary commands on the user's machine; the best security posture available to a tool with that privilege is being small enough to read before installing. A PR adding a package needs a very strong argument.

**Silence on failure is a contract.** Any new code path in `hook.js` must be unable to throw, print to stderr, or exit non-zero. `cli.js` is the exception — it is a diagnostic and is expected to report problems.

**Directives must survive the scope guard.** Any new directive line has to be compatible with *"do the whole task, spend less doing it."* A line that would make the model deliver less is out of scope for this project. See [Design Principles](Design-Principles).

---

## Good first contributions

- **A test suite.** The modules are already shaped for one: `usage.read()` takes an injectable `now`, `nudge.build()` is pure over `(reading, config)`, and neither touches stdout. Node's built-in `node:test` keeps the zero-dependency rule.
- **Config validation in `cli.js`** — report unknown keys, bad tier levels, out-of-range thresholds. In the CLI only; the hook stays silent.
- **A `terse doctor` command** collecting the diagnostics from [Troubleshooting](Troubleshooting) in one run.
- **Better `--json` ergonomics** for statusline use.
- **Documentation fixes** — including this wiki.

## Likely out of scope

Not rejections on sight, but each needs an argument against [Design Principles](Design-Principles):

- Transcript parsing or local token counting (principle 4)
- A live panel, TUI, or persistent dashboard (principle 1)
- Network calls of any kind (principle 11)
- Directives that reduce task scope (principle 2)
- Enabling the ceiling by default (principle 7)

---

## Reporting a bug

Open an [issue](https://github.com/av/terse/issues) with:

- what you expected and what happened,
- `node --version` and your OS,
- `node scripts/cli.js status --json` output, **with dollar figures redacted**,
- the values of `TERSE_OFF`, `TERSE_CONFIG`, `CLAUDE_CONFIG_DIR` if set.

A hook error visible in a transcript is always a bug — that path is supposed to be unreachable.

---

## Pull requests

1. Branch from `main`.
2. Keep the diff minimal — no drive-by reformatting.
3. Walk the manual test matrix above.
4. Explain the *why* in the description; the diff already shows the what.
5. Update this wiki if behaviour or configuration changed.

---

## Licence

By contributing you agree your contributions are licensed under the MIT Licence, matching the project.
