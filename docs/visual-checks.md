# Visual checks

These are real stills from the three video exports, not mockups. Each uses the generic example text.

- [Classic Santa final frame](examples/classic-santa.jpg)
- [Bridge Fireworks final frame](examples/bridge-fireworks.jpg)
- [Electric Sleigh final frame](examples/electric-sleigh.jpg)

## What ran

| Matrix | Output inspected |
|---|---|
| 3 styles × wide video | 1280×720, 720 frames at 30 fps, 24 seconds. Generic sample. The full note holds about 7.8 seconds. |
| 3 styles × phone video | 720×1280, 900 frames at 30 fps, 30 seconds. Four longer notes force wrapping; the full copy holds about 6.3 seconds. |
| 3 styles × print | 1800×1200 final-frame PNG, nominal 300 dpi. Digital files checked; no physical printer proof. |

Opening checked around 2.15s, scene transition around 6.70s, and finished text around 23.80s for wide and 29.80s for phone. Type stays beneath the scene, wrapping keeps the punctuation and full sign-off, the wide scenes are not cropped phone exports, and the print includes the entire note plus sign-off without a screen timer. The first run's wide scene revealed an underlit firework and a pause in Classic Santa, so the final render increased the gold particle and reflection detail, shortened the Classic Santa pause, and put late sparks behind the tree.

Run `python -m unittest discover -s tests` for five checks: exact copy across wraps, layout dimensions and dwell, input rejection, deterministic output and overflow rejection. For a personalized card, repeat the visual check at the actual viewing size. The close uses original procedurally drawn art; the kit includes no private card, external media, music or platform footage. An external model using the prompts alone may not render the same art or spelling.
