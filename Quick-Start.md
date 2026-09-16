# terse Quick Start

**Five minutes from install to seeing what the model sees.**

---

## 1. Install (30 seconds)

In a Claude Code session:

```
/plugin marketplace add av/terse
/plugin install terse@terse
```

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/banner-install.png" alt="Two commands: /plugin marketplace add av/terse, then /plugin install terse@terse. Nothing to configure, silent until 50%." width="100%">

Full detail: [Installation](Installation).

---

## 2. See what is being injected right now

Clone the repo and run the status command:

```bash
git clone https://github.com/av/terse.git
cd terse
node scripts/cli.js status
```

You get one of two things.

**Below the first tier:**

```
  Window          Used    Elapsed   Resets in
  5-hour          12%     40%       3h 0m         <- binding
  weekly          8%      22%       5d 10h

  Snapshot  2m old, from /home/you/.claude.json
  Config    /home/you/.config/terse/config.json

  Injecting nothing. First tier is 50%.
```

**Above it:**

```
  Injecting (tighten):

    <budget>
    5-hour limit 78% used, resets in 1h 35m.

    - No exploratory search. If you cannot name the file, ask instead of hunting.
    - Batch independent tool calls into one message. Do not re-read files already in context.
    - Smallest correct diff. No opportunistic refactors, renames, or comment passes.

    This is a budget constraint, not a change to what was asked. Do the whole task, spend less doing it.
    </budget>
```

That block is prepended to your next prompt's context. Nothing else changes.

---

## 3. Read the `Elapsed` column

This is the column that makes a percentage mean anything.

- **78% used, 68% elapsed** — ordinary. You are roughly on pace.
- **78% used, 20% elapsed** — a window that will not survive the afternoon. terse adds *"burning ahead of the clock by 58 points"* to the header so the model knows the pressure is real, not nominal.

The **binding window** — marked `<- binding` — is whichever window is furthest along. It is the one that will actually stop you, and it is the only one mentioned to the model.

More: [Usage Snapshot](Usage-Snapshot).

---

## 4. Try a tier without waiting to hit one

Temporarily point terse at a throwaway config with a tier at 0%:

```bash
echo '{"tiers":[{"at":0,"level":"land"}]}' > /tmp/terse-test.json
TERSE_CONFIG=/tmp/terse-test.json node scripts/cli.js status
```

You will see the `land` block regardless of your real usage. This is the fastest way to read all three tiers back to back — swap `land` for `watch` or `tighten`.

Full directive text: [Budget Tiers](Budget-Tiers).

---

## 5. Turn it off when the budget is not the point

```bash
TERSE_OFF=1 claude
```

The hook exits before reading anything. No config edit, no reinstall.

---

## Where to go next

| You want to… | Read |
| --- | --- |
| Change the thresholds or the stale window | [Configuration](Configuration) |
| Understand the hook lifecycle | [How It Works](How-It-Works) |
| Hard-block expensive tools near the limit | [Tool Ceiling](Tool-Ceiling) |
| Fix "nothing is happening" | [Troubleshooting](Troubleshooting) |
| Know exactly what files it touches | [Security and Privacy](Security-and-Privacy) |
