# C — gamut mapping

> **Group:** C · **Sources:** `[[source: css-color-4]]`, `[[source: ottosson-gamut-clipping]]` · **Status:** settled

## Why this note exists

Two in-gamut sRGB colors can have an Oklab straight line between them that
leaves sRGB, because sRGB's gamut is not convex in Oklab. A derived bright end
(same hue and chroma, lighter) can also leave it — a saturated yellow cannot be
made much lighter without losing chroma. Every computed color must still be a
displayable `#rrggbb`, and the choice of *how* to bring it back decides whether
a scale keeps its hue.

## What vogix2 takes

**CSS Color 4's binary search with local MINDE** (`[[source: css-color-4]]`
section 14.2.2): in OkLCh, hold lightness and hue, binary-search chroma
downward until the color is in gamut, and at each step accept the clipped
color once it is within one just-noticeable difference of the target —
"one JND is an OkLCh difference of 0.02" with deltaEOK, epsilon 0.0001 (section
14.2.1). Colors at lightness ≥ 1 map to white, ≤ 0 to black.

Holding lightness is what a scale needs: a mapped level keeps the lightness
of its point on the line, so the scale's lightness progression survives. Holding hue keeps a role recognisable. The
local-MINDE acceptance is why a hue may turn by a few degrees at low chroma
(the clipped color is within one JND of the target, not identical);
`scripts/test_vogix2.py` bounds it.

## What vogix2 does not use

| method | why not |
|---|---|
| per-channel clipping | Shifts hue and lightness, sometimes visibly (Ottosson shows the failure: `[[source: ottosson-gamut-clipping]]`). |
| Ottosson's analytic gamut clipping | Faster and elegant, but a second algorithm to implement in every consumer; CSS Color 4's is specified step by step, so every consumer can reproduce it exactly. |
| EdgeSeeker / ray trace (CSS Color 4 14.2.3–14.2.6) | Faster, table- or geometry-based; the binary search is the simplest to state normatively and to reproduce exactly. |
