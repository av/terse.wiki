# Troubleshooting terse

**Start here, always:**

```bash
node scripts/cli.js status
```

The CLI runs the same code path as the hook, but — unlike the hook — it reports problems instead of exiting silently. Nearly every issue below is diagnosed by that one command.

Before assuming something is broken, check this list — **most "terse is not working" reports are one of these five, working as designed:**

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/diagram-silence.png" alt="Five conditions that produce silence — TERSE_OFF, no snapshot, snapshot older than six hours, binding window below 50%, any error — and the one remaining case that produces a budget block." width="100%">

---

## Nothing is being injected

### 1. Are you actually above the first tier?

```
  Injecting nothing. First tier is 50%.
```

This is terse working correctly. Below 50% of the binding window it is designed to say nothing.

To confirm the machinery works, force a tier:

```bash
echo '{"tiers":[{"at":0,"level":"watch"}]}' > /tmp/terse-test.json
TERSE_CONFIG=/tmp/terse-test.json node scripts/cli.js status
```

If a block appears, everything is fine — you are simply not near a limit.

### 2. Is `node` on `PATH`?

The hooks invoke `node` directly. If Claude Code's environment cannot resolve it, the hook fails and — by design — fails silently.

```bash
node --version
which node
```

Version managers (nvm, fnm, asdf, volta) are the usual culprit: `node` resolves in your interactive shell via a profile hook, but not in the non-interactive environment Claude Code spawns hooks in. Fix by ensuring a `node` is on the base `PATH`, for example:

```bash
sudo ln -s "$(which node)" /usr/local/bin/node
```

### 3. Is the plugin installed and enabled?

```
/plugin
```

`terse` should be listed and enabled. Reinstall if not:

```
/plugin marketplace update terse
/plugin install terse@terse
```

### 4. Is `TERSE_OFF` set?

```bash
echo "$TERSE_OFF"
```

`1` or `true` disables everything. Unset it: `unset TERSE_OFF`.

### 5. Is the snapshot too old?

```
  Snapshot  8h 20m old, from /home/you/.claude.json
```

Past `silentAfterMinutes` (default 360) terse injects nothing at all. Run one interactive prompt so Claude Code refreshes the snapshot, then check again. See [Usage Snapshot](Usage-Snapshot).

---

## `No usage snapshot found (no-snapshot)`

The message tells you the fix: Claude Code writes the snapshot to `~/.claude.json` after a request. Send one prompt in an interactive session and retry.

If it persists:

**Check the file has the block at all:**

```bash
node -e "console.log(!!require(require('os').homedir()+'/.claude.json').cachedUsageUtilization)"
```

**Check `CLAUDE_CONFIG_DIR`.** If set, terse looks in `$CLAUDE_CONFIG_DIR/.claude.json` first and falls back to `~/.claude.json`. A snapshot written somewhere neither path covers will not be found.

```bash
echo "$CLAUDE_CONFIG_DIR"
ls -la "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.claude.json" ~/.claude.json 2>/dev/null
```

**Validate the JSON.** A corrupt `~/.claude.json` parses as no snapshot:

```bash
node -e "JSON.parse(require('fs').readFileSync(require('os').homedir()+'/.claude.json','utf8'));console.log('ok')"
```

**Consider your plan.** An account without enforced usage windows has nothing to report, and terse correctly stays quiet.

---

## `No usage snapshot found (no-windows)`

The file has a `cachedUsageUtilization` block, but no window carried a numeric `utilization` — typically all four are `null`. This happens right after a fresh login, before the first usage fetch has returned. Send a prompt and retry.

---

## Config changes have no effect

terse falls back to defaults **silently** when config is missing or malformed. There is no warning.

**1. Confirm the path terse actually resolved:**

```bash
node scripts/cli.js status
```

```
  Config    /home/you/.config/terse/config.json
```

If that is not the file you edited, `TERSE_CONFIG` or `XDG_CONFIG_HOME` is redirecting it. See [Environment Variables](Environment-Variables).

**2. Validate the JSON:**

```bash
node -e "console.log(JSON.parse(require('fs').readFileSync(process.argv[1],'utf8')))" ~/.config/terse/config.json
```

Trailing commas and comments are the usual mistakes — this is strict JSON, not JSON5.

**3. Remember that `tiers` replaces, not merges.** Writing:

```json
{ "tiers": [{ "at": 40, "level": "watch" }] }
```

leaves you with exactly one tier — `tighten` and `land` are gone. List every tier you want. See [Configuration](Configuration).

No restart is needed; config is re-read on every invocation.

---

## The numbers look wrong

terse does no arithmetic on the usage percentage — it reports what the account snapshot says. If `terse status` disagrees with `/usage`:

**Check the snapshot age.** A 40-minute-old snapshot legitimately lags the live bars. `/usage` triggers a refresh; terse only reads the cache.

**Check which file was read.** The `Snapshot` line names it. With multiple Claude Code installs or a `CLAUDE_CONFIG_DIR`, you may be reading a different account's cache.

**Check which window is binding.** terse quotes the *highest-used* window. If your weekly is at 82% and your 5-hour at 30%, terse talks about the weekly — which is correct, and is often the surprise.

---

## `Elapsed` shows `-`

`resets_at` is missing or unparseable for that window, so elapsed percentage and pace cannot be computed. The used percentage still works and tiers still fire; only the `resets in …` and pace clauses are omitted. Nothing to fix.

---

## The model ignores the budget block

The block is a constraint the model weighs, not a hard rule. If it is being under-weighted:

- **Move the tiers earlier** so `tighten` arrives before the situation is urgent.
- **Enable the [Tool Ceiling](Tool-Ceiling)** for a hard stop on the calls that actually cost the most.
- **Check the block is really arriving** — run `node scripts/cli.js status` and confirm the `Injecting (...)` section is present.

Note that the block deliberately does not constrain *scope*. A model that keeps doing the whole task while reading more narrowly is terse working as designed, not ignoring it.

---

## The ceiling is enabled but nothing is blocked

Work down the list in [Tool Ceiling → When the ceiling does not fire](Tool-Ceiling#when-the-ceiling-does-not-fire). The most common causes:

1. The binding window has not reached `ceiling.at` (default 95) yet.
2. The tool name does not match exactly — matching is case-sensitive, and MCP tools use `mcp__server__tool`.
3. The snapshot is older than `silentAfterMinutes`; the ceiling stands down rather than block on stale data.

Test directly:

```bash
echo '{"tool_name":"WebSearch"}' | node scripts/hook.js --event PreToolUse
```

Deny JSON means it is working; empty output means one of the conditions above applies.

---

## Prompts feel slower

The hook has a 5-second timeout in `hooks.json`, and in practice does a single small file read — typically a few milliseconds. If prompts are noticeably slower, the likely cause is `node` startup on a cold filesystem or a very large `~/.claude.json`.

Measure it:

```bash
time (echo '{}' | node scripts/hook.js --event UserPromptSubmit)
```

If that is fast and prompts are still slow, terse is not the cause. Confirm by running a session with `TERSE_OFF=1`.

---

## Hook errors appear in the transcript

This should be impossible. Every failure path exits 0 with no output, and `main()` ends in `.catch(() => process.exit(0))`.

If you see one, it is a genuine bug. Please open an [issue](https://github.com/av/terse/issues) with:

- the error text,
- `node --version` and your OS,
- `node scripts/cli.js status --json` output, with any dollar figures redacted.

---

## Still stuck

Collect the diagnostic set:

```bash
node --version
echo "TERSE_OFF=$TERSE_OFF TERSE_CONFIG=$TERSE_CONFIG CLAUDE_CONFIG_DIR=$CLAUDE_CONFIG_DIR"
node scripts/cli.js status
```

and file it at [github.com/av/terse/issues](https://github.com/av/terse/issues).
