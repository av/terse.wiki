# Installing terse in Claude Code

**To install terse, run two commands in a Claude Code session:**

```
/plugin marketplace add av/terse
/plugin install terse@terse
```

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/banner-install.png" alt="Two commands: /plugin marketplace add av/terse, then /plugin install terse@terse. Nothing to configure, silent until 50%." width="100%">

That is the whole install. There is nothing to configure, no API key, no account to create. terse stays silent until you cross 50% of your binding usage window.

---

## Requirements

| Requirement | Detail |
| --- | --- |
| **Claude Code** | Any version with plugin and hook support (`/plugin` command available). |
| **Node.js** | Must be on `PATH` as `node`. The hooks are plain Node scripts — no npm install, no dependencies. |
| **A Claude Code subscription with usage limits** | terse reads the account usage snapshot Claude Code caches. Without one there is nothing to report. |
| **Operating system** | macOS, Linux, Windows — anything that runs Claude Code and Node.js. |

Check Node is available:

```bash
node --version
```

If that fails, install Node.js from [nodejs.org](https://nodejs.org) (any current LTS is fine) and restart your terminal.

---

## Step by step

### 1. Add the marketplace

In a Claude Code session:

```
/plugin marketplace add av/terse
```

This registers the `terse` marketplace from the GitHub repository `av/terse`. Claude Code clones the repo and reads `.claude-plugin/marketplace.json`.

### 2. Install the plugin

```
/plugin install terse@terse
```

The syntax is `plugin-name@marketplace-name`. Both are `terse` here.

### 3. Verify

Ask Claude Code to list installed plugins:

```
/plugin
```

`terse` should appear as installed and enabled. To see what the model is actually being told, run the CLI from a clone of the repo:

```bash
node scripts/cli.js status
```

```
  Window          Used    Elapsed   Resets in
  5-hour          78%     68%       1h 35m        <- binding
  weekly          41%     57%       3d

  Snapshot  5m old, from /home/you/.claude.json
  Config    /home/you/.config/terse/config.json

  Injecting (tighten):

    <budget>
    5-hour limit 78% used, resets in 1h 35m.
    ...
```

See [CLI Reference](CLI-Reference) for the full output format.

---

## Alternative: manual installation

If you prefer not to use the marketplace, or you want to run a modified copy:

```bash
git clone https://github.com/av/terse.git ~/src/terse
```

Then register the local directory as a plugin marketplace:

```
/plugin marketplace add ~/src/terse
/plugin install terse@terse
```

Claude Code resolves `${CLAUDE_PLUGIN_ROOT}` to the plugin directory, so the hooks in `hooks/hooks.json` find `scripts/hook.js` regardless of where you cloned it.

---

## Updating

```
/plugin marketplace update terse
```

Then reinstall or restart the session if Claude Code prompts you to.

Your configuration is **not** touched by an update. It lives at `~/.config/terse/config.json`, outside the plugin directory, precisely so a plugin update can never overwrite it. See [Configuration](Configuration).

---

## Disabling without uninstalling

Three options, from most temporary to most permanent:

**One session**

```bash
TERSE_OFF=1 claude
```

The hook exits immediately, before reading anything.

**Persistently, but keep the plugin**

Set the first tier above 100 so it can never fire:

```json
{ "tiers": [{ "at": 101, "level": "watch" }] }
```

**Via Claude Code**

```
/plugin
```

and disable `terse` from the plugin menu.

---

## Uninstalling

```
/plugin uninstall terse@terse
```

Optionally remove the marketplace and your config:

```
/plugin marketplace remove terse
```

```bash
rm -rf ~/.config/terse
```

terse writes nothing else anywhere on disk. It has no cache, no log file, no state directory.

---

## Installation troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `/plugin` is not recognised | Claude Code predates plugin support | Update Claude Code |
| Plugin installs but nothing is ever injected | You are below 50%, or `node` is not on `PATH` | Run `node scripts/cli.js status`; see [Troubleshooting](Troubleshooting) |
| `No usage snapshot found (no-snapshot)` | Claude Code has not written a snapshot yet | Send one prompt in an interactive session, then retry |
| Hook errors in the transcript | Should be impossible — every failure path exits 0 silently | Open an [issue](https://github.com/av/terse/issues) |

More in **[Troubleshooting](Troubleshooting)**.
