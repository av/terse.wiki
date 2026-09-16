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
