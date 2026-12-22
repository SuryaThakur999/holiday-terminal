<p align="center"><img src="docs/hero.jpg" alt="A winter bridge, a dotted tree, and a typed holiday note" width="860"></p>
<h1 align="center">Holiday Terminal</h1>
<p align="center">Three quiet holiday postcard styles. Your words, typed exactly as written.</p>
<p align="center"><img src="https://img.shields.io/badge/Python-3.10%2B-24465e" alt="Python 3.10 or newer"> <img src="https://img.shields.io/badge/Export-MP4%20%7C%20PNG-a47747" alt="MP4 and PNG"> <img src="https://img.shields.io/badge/Render-local-397961" alt="Local rendering"> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-712e42" alt="MIT license"></a></p>

Copy one of the [three prompts](prompts/), or skip the prompt and edit the example JSON. The renderer paints the scene and types your actual text. It does not ask an image model to draw letters.

## Quick start

Install Python 3.10 or newer and FFmpeg (needed for MP4 only). Run the following from this folder:

```sh
python -m pip install -r requirements.txt
cp examples/postcard.json local.json
python render.py --style bridge-fireworks --format wide --text local.json --out out/card.mp4
```

On Windows, copy `examples/postcard.json` to `local.json` in File Explorer, or use PowerShell's `Copy-Item`. Edit the lines in `local.json` first; `local.json` and `out/` are ignored by Git. DejaVu Sans Mono, when installed, gives the type seen in the examples. A fallback font may change the wrapping; preview it first.

| Style | What happens | Prompt |
|---|---|---|
| Classic Santa | Santa and reindeer fly across a midnight sky, then the tree lights up. | [Classic Santa](prompts/classic-santa.md) |
| Bridge Fireworks | A sleigh crosses a bridge and the water catches the gold burst; smaller bursts return near the end. | [Bridge Fireworks](prompts/bridge-fireworks.md) |
| Electric Sleigh | An unbranded electric sleigh glides over the river with a mint underglow. | [Electric Sleigh](prompts/electric-sleigh.md) |

## Preview, then send or print

```sh
python render.py --style classic-santa --format phone --text local.json --still 5 --out out/phone.png
python render.py --style electric-sleigh --format print --text local.json --out out/print.png
```

- **Wide:** 1280×720. **Phone:** 720×1280. Both are H.264 MP4, silent, at 30 fps by default.
- **Print:** 1800×1200 PNG with 300 dpi metadata, sized for a 6×4 inch landscape print. Print at 100% or preview the printer's scaling. There is no bleed beyond the PNG edge; if your printer clips, use its fit-to-page option.
- The terminal stays below the scene in each format. Check the first and last frames at their intended display size and read the note and sign-off out loud. If a display clips the text, shorten it and rerun before sharing.
- Set `opening`, `greeting`, `wish`, or `signature` to an empty string to omit it. Keep `note` an array of one to four lines. Long lines wrap at spaces; text that cannot fit gives an error instead of silently truncating or shrinking. This renderer targets Latin text with the supplied font. Check other scripts and symbols visually; font fallback is not guaranteed for every character.
- The typed note holds for at least six seconds. Shorten the copy if it feels rushed, or extend the final frame in a video editor. The rendered still is kept locally; this tool never sends it to anyone.

The artwork is drawn by this program using original shapes and pixel particles. It follows the look of an ASCII terminal holiday card, rather than reproducing a third-party video. The prompts can also be used with another video tool, but a prompt-only result is a guess; typeset the words separately and verify the output.

## Verify

```sh
python -m unittest discover -s tests
```

See [visual checks](docs/visual-checks.md) for rendered examples and what was inspected.
