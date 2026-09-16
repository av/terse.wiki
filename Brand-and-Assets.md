# Brand and Assets

Everything lives in [`assets/`](https://github.com/av/terse/tree/main/assets) in the repository.

---

## The mark

`assets/logo.svg` — geometry only, no type. **Three rules of decreasing length: a paragraph getting shorter.**

That is the whole product in one shape. terse does not remove what you asked for; it removes the length it takes to get there. `logo.png` is a raster export of the same mark.

## The wordmark

| File | Use on |
| --- | --- |
| `assets/wordmark-light.png` | light backgrounds |
| `assets/wordmark-dark.png` | dark backgrounds |

Both are used in the README via a `<picture>` element with `prefers-color-scheme`, so the right one appears in either GitHub theme:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.png">
  <img src="assets/wordmark-light.png" alt="terse" width="420">
</picture>
```

---

## Palette

| Name | Hex | Role |
| --- | --- | --- |
| Ink | `#101014` | Text on light, background on dark |
| Bone | `#e8e6e1` | Background on light, text on dark |
| Slate | `#6f6f7a` | Secondary text, rules, inactive states |
| Amber | `#d8863b` | **Only ever marks the binding window** |

The amber rule is the one that matters. It is not an accent colour to be sprinkled around — it appears exactly where the binding window is indicated, and nowhere else. One colour, one meaning. Using it for a button or a heading breaks the system.

## Typography

**Source Code Pro** throughout — mark, wordmark, posters, and diagrams. The product is a block of monospaced text injected into a terminal-adjacent tool; the identity matches what you actually see.

---

## Posters

| File | Subject |
| --- | --- |
| `assets/poster-og.png` | The core claim — *5-hour limit 78% used, resets in 1h 35m. No exploratory search. Smallest correct diff.* Doubles as the Open Graph image. |
| `assets/poster-tiers.png` | The tier ladder — below 50% silent, 50% `watch`, 75% `tighten`, 90% `land`. |
| `assets/poster-square.png` | The distinction — *a usage bar shows you 78%; terse shows the model a budget block with directives.* |

`poster-og.png` is the image that appears when the repository is shared on social platforms or in chat.

---

## Wiki graphics

The diagrams in this wiki are generated, not drawn, so they stay correct when the numbers change. They live in the wiki repository under `assets/`, alongside the script that produces them.

<img src="https://raw.githubusercontent.com/wiki/av/terse/assets/banner-home.png" alt="The terse mark at poster scale: three rules of decreasing length, the last one amber." width="100%">

| File | Page | Subject |
| --- | --- | --- |
| `banner-home.png` | [Home](Home) | The mark at poster scale — *the paragraph gets shorter, the task does not.* |
| `banner-install.png` | [Installation](Installation), [Quick Start](Quick-Start) | The two install commands. |
| `diagram-pipeline.png` | [How It Works](How-It-Works) | The five steps between pressing enter and the model answering. |
| `diagram-pace.png` | [Usage Snapshot](Usage-Snapshot) | The same 78% in three situations — why `Elapsed` is the column that matters. |
| `diagram-silence.png` | [How It Works](How-It-Works), [Troubleshooting](Troubleshooting) | The five conditions that produce silence. |
| `diagram-ceiling.png` | [Tool Ceiling](Tool-Ceiling) | The guard chain, every branch failing open. |
| `diagram-architecture.png` | [Architecture](Architecture) | Each source file as a rule proportional to its line count. |
| `diagram-audience.png` | [Home](Home), [Comparison](Comparison-and-Alternatives) | A bar read by you vs a block read by the model. |
| `mark-sidebar.png` | sidebar | Small wide mark. |

All are 1200×630 (the sidebar mark is 560×150), matching the repository posters.

### Regenerating them

```bash
git clone https://github.com/av/terse.wiki.git
cd terse.wiki/assets
python3 generate.py
```

Requires Pillow and Source Code Pro installed system-wide (`adobe-source-code-pro-fonts` on Fedora, `fonts-source-code-pro` on Debian/Ubuntu, `brew install --cask font-source-code-pro` on macOS).

`generate.py` holds the palette, the shared page chrome (eyebrow, wordmark, two footers), and one function per image. Adding a diagram means adding a function and a line at the bottom — the chrome and colours come for free, which is what keeps the set consistent.

### The rules that keep the set coherent

Three constraints do most of the work:

1. **One amber mark per image**, always on the thing that binds — the stub rule, the `deny`, the `<budget>`, the window that will not last. If a second amber element appears, the first one stops meaning anything.
2. **Rules, not bars or gauges.** Quantity is shown as a rule whose length is the quantity. `diagram-architecture.png` is the clearest case: the source files, sorted by length, are literally the logo.
3. **The same frame every time** — eyebrow top-left, wordmark top-right, claim bottom-left, URL bottom-right, 96px margins. Only the middle changes.

---

## Badges

Badges use the same two colours as everything else: ink `#101014` as the label, amber `#d8863b` as the value. Style is `flat-square` throughout — never mix styles in one row.

```
labelColor=101014   value/count colour=d8863b   style=flat-square
```

**The traffic counter** lives in `_Footer.md`, which GitHub renders on every wiki page. One badge, one counter, every page counted once — putting a second copy on Home would double-count Home views.

```markdown
<a href="https://visitorbadge.io/status?path=https%3A%2F%2Fgithub.com%2Fav%2Fterse%2Fwiki"><img
  src="https://api.visitorbadge.io/api/combined?path=https%3A%2F%2Fgithub.com%2Fav%2Fterse%2Fwiki&label=wiki%20visitors&labelColor=%23101014&countColor=%23d8863b&style=flat-square"
  alt="Wiki visitors — total and today"></a>
```

`api/combined` shows `total / today`. The `path` is an opaque counter key, so the wiki (`…%2Fterse%2Fwiki`) and the repository (`…%2Fterse`) keep separate tallies — worth preserving, since it is the one way to tell whether the wiki earns its own traffic or only receives README spillover.

**Identity badges** on [Home](Home) and in the README:

| Badge | Endpoint |
| --- | --- |
| Claude Code plugin | `img.shields.io/badge/Claude%20Code-plugin-d8863b` |
| Stars | `img.shields.io/github/stars/av/terse` |
| Licence | `img.shields.io/github/license/av/terse` |
| Source | `img.shields.io/badge/source-av%2Fterse-101014` |
| Harbor, Discord | ink label, amber logo — the shared ecosystem badges |

### Two things to know about counter accuracy

**GitHub proxies third-party images through Camo.** visitorbadge sees Camo's request, not the reader's browser, so "visitors" means *page renders*, deduplicated as well as a proxy allows. It is a sound relative signal — trends, spikes after a post — and a soft absolute number. Every GitHub README counter shares this limitation.

**Counters only count rendered pages.** Traffic arriving through search, an LLM answer citing the wiki, or a `git clone` of the wiki repo does not increment it. For the real picture, read it next to **Insights → Traffic** on the repository, which GitHub measures server-side.

---

## Using the assets

The assets are part of an MIT-licensed repository, so you may use them to refer to terse — in a blog post, a plugin directory listing, a comparison table, a talk.

Please:

- **Do not restyle the mark** — no recolouring, stretching, rotating, or adding effects.
- **Do not use amber for anything other than a binding-window indicator** if you are extending the system.
- **Do not imply endorsement** of a fork or derivative by using the mark as its identity.

Link back to [github.com/av/terse](https://github.com/av/terse) where it makes sense.

---

## Author

Ivan — [github.com/av](https://github.com/av)
