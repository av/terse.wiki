#!/usr/bin/env python3
"""Generate the terse wiki graphics.

Same visual system as the repo posters: ink field, Source Code Pro throughout,
three rules of decreasing length as the recurring motif, and exactly one amber
mark per image - always on the thing that binds.

    python3 generate.py

Requires Source Code Pro (adobe-source-code-pro-fonts) and Pillow.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
LEFT, RIGHT = 96, 1104

INK = (16, 16, 20)
BONE = (232, 230, 225)
MUTED = (161, 160, 158)
SLATE = (111, 111, 122)
DIM = (74, 74, 84)
RULE = (36, 36, 44)
AMBER = (216, 134, 59)

FONT_DIR = "/usr/share/fonts/adobe-source-code-pro-fonts"
FACES = {
    "light": "SourceCodePro-Light.otf",
    "regular": "SourceCodePro-Regular.otf",
    "medium": "SourceCodePro-Medium.otf",
    "semibold": "SourceCodePro-Semibold.otf",
    "bold": "SourceCodePro-Bold.otf",
}
_cache = {}


def font(weight, size):
    key = (weight, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, FACES[weight]), size)
    return _cache[key]


def advance(f):
    """Monospace advance width for one character."""
    return f.getlength("M")


def text(d, xy, s, f, fill, tracking=0, anchor="ls"):
    """Draw text, optionally letterspaced. Returns the x cursor after the run."""
    x, y = xy
    if not tracking:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        return x + d.textlength(s, font=f)
    step = advance(f) + tracking
    if anchor.startswith("r"):
        x -= step * len(s)
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += step
    return x


def runs(d, x, y, parts, tracking=0):
    """Draw [(string, font, colour), ...] end to end on one baseline."""
    for s, f, c in parts:
        x = text(d, (x, y), s, f, c, tracking=tracking)
    return x


def rule(d, x, y, w, h, fill, radius=None):
    r = h / 2 if radius is None else radius
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill)


def hairline(d, y, x0=LEFT, x1=RIGHT, fill=RULE):
    d.rectangle([x0, y, x1, y + 1], fill=fill)


def canvas():
    img = Image.new("RGB", (W, H), INK)
    return img, ImageDraw.Draw(img)


def chrome(d, eyebrow, foot_left, wordmark=True, foot_right="github.com/av/terse"):
    """The frame every poster shares: eyebrow, wordmark, two footers."""
    text(d, (LEFT, 92), eyebrow.upper(), font("medium", 17), SLATE, tracking=5)
    if wordmark:
        text(d, (RIGHT, 94), "terse", font("bold", 40), BONE, anchor="rs")
    if foot_left:
        text(d, (LEFT, 566), foot_left, font("regular", 26), MUTED)
    if foot_right:
        text(d, (RIGHT, 566), foot_right, font("regular", 22), SLATE, anchor="rs")


def save(img, name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    img.save(path)
    print(f"  {name}  {img.width}x{img.height}")


# ---------------------------------------------------------------- banner-home

def banner_home():
    """The mark at poster scale, and the claim it encodes."""
    img, d = canvas()
    chrome(d, "the wiki", "install · behaviour · config · internals")

    # Three rules of decreasing length. The stub is amber - the one mark that
    # matters. Same geometry as logo.svg, scaled up.
    rule(d, LEFT, 196, 600, 26, DIM)
    rule(d, LEFT, 252, 375, 26, DIM)
    rule(d, LEFT, 308, 150, 26, AMBER)

    text(d, (LEFT, 412), "the paragraph gets shorter.", font("regular", 36), BONE)
    text(d, (LEFT, 462), "the task does not.", font("regular", 36), SLATE)
    save(img, "banner-home.png")


# ------------------------------------------------------------- banner-install

def banner_install():
    """Two commands, nothing else."""
    img, d = canvas()
    chrome(d, "install", "node on PATH · zero dependencies")

    f = font("regular", 30)
    for i, cmd in enumerate(("/plugin marketplace add av/terse",
                             "/plugin install terse@terse")):
        y = 232 + i * 58
        text(d, (LEFT, y), "$", f, DIM)
        text(d, (LEFT + 44, y), cmd, f, BONE)

    hairline(d, 372)
    runs(d, LEFT, 434, [
        ("nothing to configure. silent until ", font("regular", 28), SLATE),
        ("50%", font("medium", 28), AMBER),
        (".", font("regular", 28), SLATE),
    ])
    save(img, "banner-install.png")


# ----------------------------------------------------------- diagram-pipeline

def diagram_pipeline():
    """What happens between enter and the answer."""
    img, d = canvas()
    chrome(d, "what happens when you press enter", "one file read, every prompt")

    steps = [
        ("UserPromptSubmit fires", "before the prompt reaches the model"),
        ("read the snapshot", "~/.claude.json · cachedUsageUtilization"),
        ("pick the binding window", "whichever is furthest along"),
        ("match a tier", "50 watch · 75 tighten · 90 land"),
        ("write <budget> to stdout", "appended to the model's context"),
    ]
    spine = LEFT + 7
    top, step_h = 188, 68
    d.rectangle([spine, top, spine + 1, top + (len(steps) - 1) * step_h], fill=RULE)

    for i, (title, note) in enumerate(steps):
        y = top + i * step_h
        last = i == len(steps) - 1
        colour = AMBER if last else SLATE
        d.ellipse([spine - 6, y - 6, spine + 7, y + 7], fill=colour)
        text(d, (LEFT + 44, y + 9), title, font("medium", 27),
             BONE if last else MUTED)
        text(d, (560, y + 9), note, font("regular", 23), SLATE)
    save(img, "diagram-pipeline.png")


# --------------------------------------------------------------- diagram-pace

def diagram_pace():
    """Why the elapsed column is the one that makes a percentage mean anything."""
    img, d = canvas()
    chrome(d, "used, against the clock", "same 78%, three different situations")

    track_x, track_w = 452, 560
    rows = [
        (78, 68, "ordinary", SLATE),
        (78, 20, "will not last the afternoon", AMBER),
        (78, 95, "nearly over anyway", SLATE),
    ]

    # Legend: the bar is what you spent, the tick is where the clock is.
    f_leg = font("regular", 20)
    rule(d, track_x, 186, 26, 9, DIM)
    text(d, (track_x + 38, 197), "spent", f_leg, SLATE)
    d.rectangle([track_x + 160, 180, track_x + 161, 202], fill=BONE)
    text(d, (track_x + 176, 197), "where the clock is", f_leg, SLATE)

    for i, (used, elapsed, verdict, colour) in enumerate(rows):
        y = 250 + i * 92
        text(d, (LEFT, y + 9), f"{used}% used", font("regular", 27), MUTED)
        text(d, (LEFT + 176, y + 9), f"{elapsed}% in", font("regular", 27), DIM)

        rule(d, track_x, y - 5, track_w, 10, RULE)          # the window
        rule(d, track_x, y - 5, track_w * used / 100, 10, colour)  # spent
        tick = track_x + track_w * elapsed / 100            # where the clock is
        d.rectangle([tick - 1, y - 20, tick + 1, y + 16], fill=BONE)

        text(d, (LEFT, y + 46), verdict, font("regular", 22),
             AMBER if colour is AMBER else DIM)
    save(img, "diagram-pace.png")


# ------------------------------------------------------- guard-chain diagrams

def guard_chain(name, eyebrow, guards, outcome, outcome_note, foot):
    """Shared layout: a list of conditions, a rule, then the one case left."""
    img, d = canvas()
    chrome(d, eyebrow, foot)

    f_cond, f_out = font("regular", 26), font("regular", 26)
    col = 720
    top = 190
    for i, cond in enumerate(guards):
        y = top + i * 48
        text(d, (LEFT, y), cond, f_cond, MUTED)
        text(d, (col, y), outcome[0], f_out, DIM)

    y = top + (len(guards) - 1) * 48 + 34
    hairline(d, y)
    y += 46
    text(d, (LEFT, y), outcome[1], font("medium", 26), BONE)
    text(d, (col, y), outcome[2], font("medium", 26), AMBER)
    text(d, (LEFT, y + 40), outcome_note, font("regular", 22), SLATE)
    save(img, name)


def diagram_silence():
    guard_chain(
        "diagram-silence.png",
        "when terse says nothing",
        ["TERSE_OFF=1", "no snapshot on this machine",
         "snapshot older than 6 hours", "binding window below 50%",
         "any error, anywhere"],
        ("silent", "none of the above", "<budget>"),
        "a budget line on every prompt is itself a cost.",
        "silence is the default",
    )


def diagram_ceiling():
    guard_chain(
        "diagram-ceiling.png",
        "the ceiling fails open",
        ["ceiling.enabled is false", "tool is not in the list",
         "no snapshot could be read", "snapshot is stale",
         "binding window below 95%"],
        ("allow", "every guard passed", "deny"),
        "a bug here can cost you tokens. it cannot stop you working.",
        "opt-in, off by default",
    )


# ------------------------------------------------------- diagram-architecture

def diagram_architecture():
    """The whole source, as rules of decreasing length. The mark, as data."""
    img, d = canvas()
    chrome(d, "small enough to read before installing", "zero dependencies · no build step")

    files = [
        ("scripts/usage.js", 134), ("scripts/hook.js", 108),
        ("scripts/nudge.js", 79), ("scripts/cli.js", 75),
        ("scripts/config.js", 57), ("hooks/hooks.json", 29),
    ]
    bar_x, unit = 430, 3.9
    for i, (name, lines) in enumerate(files):
        y = 188 + i * 44
        text(d, (LEFT, y + 8), name, font("regular", 25), MUTED)
        rule(d, bar_x, y - 7, lines * unit, 15, DIM)
        text(d, (bar_x + lines * unit + 20, y + 8), str(lines), font("regular", 23), SLATE)

    hairline(d, 448, x0=bar_x)
    runs(d, bar_x, 492, [
        ("482", font("medium", 27), AMBER),
        (" lines, all of it", font("regular", 27), SLATE),
    ])
    save(img, "diagram-architecture.png")


# ----------------------------------------------------------- diagram-audience

def diagram_audience():
    """The distinction the whole project rests on."""
    img, d = canvas()
    chrome(d, "who the number is written for", "same number, different reader")

    mid = W // 2
    d.rectangle([mid, 170, mid + 1, 508], fill=RULE)
    lx, rx = LEFT, mid + 72

    text(d, (lx, 216), "/usage", font("medium", 32), MUTED)
    text(d, (rx, 216), "terse", font("medium", 32), BONE)

    # left: a bar you read
    rule(d, lx, 268, 380, 14, RULE)
    rule(d, lx, 268, 380 * 0.78, 14, DIM)
    text(d, (lx + 396, 283), "78%", font("regular", 24), DIM)

    # right: a block the model reads
    f = font("regular", 22)
    text(d, (rx, 272), "<budget>", f, DIM)
    text(d, (rx, 302), "5-hour limit 78% used.", f, MUTED)
    text(d, (rx, 332), "- no exploratory search", f, MUTED)
    text(d, (rx, 362), "</budget>", f, DIM)

    text(d, (lx, 428), "read by you", font("medium", 27), SLATE)
    text(d, (lx, 466), "you decide to slow down", font("regular", 23), DIM)
    text(d, (rx, 428), "read by the model", font("medium", 27), AMBER)
    text(d, (rx, 466), "it works tighter, on its own", font("regular", 23), SLATE)
    save(img, "diagram-audience.png")


# ---------------------------------------------------------------- sidebar mark

def sidebar_mark():
    """A small wide mark for the wiki sidebar."""
    img = Image.new("RGB", (560, 150), INK)
    d = ImageDraw.Draw(img)
    rule(d, 28, 34, 230, 12, DIM)
    rule(d, 28, 60, 144, 12, DIM)
    rule(d, 28, 86, 58, 12, AMBER)
    text(d, (300, 78), "terse", font("bold", 46), BONE)
    text(d, (302, 110), "budget, where the model", font("regular", 17), SLATE)
    text(d, (302, 132), "can see it", font("regular", 17), SLATE)
    save(img, "mark-sidebar.png")


if __name__ == "__main__":
    print("terse wiki graphics")
    banner_home()
    banner_install()
    diagram_pipeline()
    diagram_pace()
    diagram_silence()
    diagram_ceiling()
    diagram_architecture()
    diagram_audience()
    sidebar_mark()
