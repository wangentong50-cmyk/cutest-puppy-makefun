# Strategy — Draw the Cutest Puppy

## Approach
`main.py` draws one cute puppy entirely with code: shapes, pixels,
and procedural drawing on a 1024x1024 canvas. No photo, no copied
artwork, no external assets, and no network access are used.

## Why code-drawn
Drawing with primitives guarantees originality and reproducibility.
Every element is placed by explicit coordinates, so the result is
fully authored here rather than traced, embedded, or downloaded.

## Composition
A front-facing puppy sits centered on grass under a blue sky:
floppy ears, an eye-patch spot, big round eyes with highlights,
a cream muzzle, tongue sticking out, blush cheeks, and a red
collar with a gold tag. Supporting details — a red ball, a bone,
sun, clouds, a butterfly, and hearts — add charm without clutter,
keeping the puppy the clear focal point.

## Determinism and offline behavior
Pure Python standard library only, with a hand-written canvas and
PNG encoder. No randomness, time, or environment input affects the
pixels, so the program is offline and deterministic.

## Verification
Run `python3 main.py` twice into separate output directories and
compare the two `entry.png` files (e.g. `sha256sum`): they are
byte-identical, confirming deterministic output.
