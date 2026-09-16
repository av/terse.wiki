# CLI Reference

terse ships one command: **`status`**, which shows exactly what the model is being told.

```bash
node scripts/cli.js status
```

```
usage: terse status [--json]
```

Run it from a clone of the repository, or from the installed plugin directory.

---

## `status`

Prints the usage snapshot, the binding window, and the `<budget>` block that would be injected right now.

```
  Window          Used    Elapsed   Resets in
  5-hour          78%     68%       1h 35m        <- binding
  weekly          41%     57%       3d

  Snapshot  5m old, from /home/you/.claude.json
  Config    /home/you/.config/terse/config.json

  Injecting (tighten):

    <budget>
    5-hour limit 78% used, resets in 1h 35m.

    - No exploratory search. If you cannot name the file, ask instead of hunting.
    - Batch independent tool calls into one message. Do not re-read files already in context.
    - Smallest correct diff. No opportunistic refactors, renames, or comment passes.

    This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.
    </budget>
```

### Reading the output

| Column | Meaning |
| --- | --- |
| **Window** | `5-hour`, `weekly`, `weekly (Opus)`, `weekly (Sonnet)` — whichever your account exposes |
| **Used** | Account-reported utilisation for that window |
| **Elapsed** | How much of the window's span has passed. `-` when `resets_at` is missing |
| **Resets in** | Time until the window refills |
| `<- binding` | The window with the highest used % — the one quoted to the model |

`Elapsed` is the column that makes a percentage mean something. 78% used 68% in is ordinary; 78% used 20% in is a window that will not last the afternoon, and the nudge says so.

**Snapshot** shows the age and the exact file read — useful when `CLAUDE_CONFIG_DIR` is in play.
**Config** shows the resolved config path — useful when a config edit seems to have no effect.

Below the tier threshold, the last section reads:

```
  Injecting nothing. First tier is 50%.
```

### Exit codes

| Code | Meaning |
| --- | --- |
| `0` | A snapshot was read successfully |
| `1` | No snapshot, no usable windows, or an unknown command |

Unlike the hooks — which are silent by design — the CLI does report problems and exits non-zero. It is a diagnostic tool.

---

## `status --json`

Machine-readable output: the full normalised reading plus the built nudge, or `null` if nothing would be injected.

```bash
node scripts/cli.js status --json
```

```json
{
  "reading": {
    "ok": true,
    "file": "/home/you/.claude.json",
    "ageMs": 312000,
    "windows": [
      {
        "key": "five_hour",
        "label": "5-hour",
        "usedPct": 78,
        "resetsAt": 1789345500000,
        "remainingMs": 5700000,
        "elapsedPct": 68.3,
        "aheadOfPace": 9.7,
        "usedDollars": null,
        "remainingDollars": null,
        "limitDollars": null
      }
    ],
    "binding": { "key": "five_hour", "...": "same object as above" }
  },
  "nudge": {
    "level": "tighten",
    "text": "<budget>\n5-hour limit 78% used, ...\n</budget>"
  }
}
```

When no snapshot is found:

```json
{ "reading": { "ok": false, "reason": "no-snapshot" }, "nudge": null }
```

| `reason` | Meaning |
| --- | --- |
| `no-snapshot` | No `cachedUsageUtilization` in either candidate file |
| `no-windows` | A snapshot exists, but no window had a numeric `utilization` |

### Scripting with it

**Current binding percentage:**

```bash
node scripts/cli.js status --json | node -e "
  let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{
    const r=JSON.parse(s).reading;
    console.log(r.ok ? Math.round(r.binding.usedPct) : '');
  })"
```

**A statusline segment:**

```bash
node scripts/cli.js status --json | jq -r '
  if .reading.ok then "\(.reading.binding.label) \(.reading.binding.usedPct|round)%" else "" end'
```

**Gate a shell script on remaining budget:**

```bash
PCT=$(node scripts/cli.js status --json | jq -r '.reading.binding.usedPct // 0')
if (( $(echo "$PCT > 90" | bc -l) )); then
  echo "Budget nearly gone — not starting the batch run." >&2
  exit 1
fi
```

---

## Testing a tier on demand

Point at a throwaway config so you do not have to wait to cross a threshold:

```bash
echo '{"tiers":[{"at":0,"level":"land"}]}' > /tmp/terse-test.json
TERSE_CONFIG=/tmp/terse-test.json node scripts/cli.js status
```

Swap `land` for `watch` or `tighten` to read each block. See [Environment Variables](Environment-Variables).

---

## Running the hook directly

The hook is a normal script; you can drive it by hand.

**Simulate a prompt submission:**

```bash
echo '{"hook_event_name":"UserPromptSubmit"}' | node scripts/hook.js --event UserPromptSubmit
```

It prints the `<budget>` block, or nothing.

**Simulate a tool call against the ceiling:**

```bash
echo '{"hook_event_name":"PreToolUse","tool_name":"WebSearch"}' | node scripts/hook.js --event PreToolUse
```

With `ceiling.enabled` false (the default) this prints nothing. Enabled and above `ceiling.at`, it prints the deny JSON. See [Tool Ceiling](Tool-Ceiling).

**Confirm the master switch:**

```bash
TERSE_OFF=1 node scripts/hook.js --event UserPromptSubmit < /dev/null
# no output, exit 0
```

---

## Adding a shorter alias

There is no npm package and no installed binary. If you want `terse status` rather than the full path:

```bash
alias terse='node ~/src/terse/scripts/cli.js'
```

Adjust the path to your clone or to the installed plugin directory.
