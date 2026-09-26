# A — color spaces

> **Group:** A · **Sources:** `[[source: ottosson-oklab]]`, `[[source: css-color-4]]`, `[[source: iec-61966-2-1]]` · **Status:** settled

## Why this note exists

A vogix2 scale is a set of colors *between* a role's normal and bright ends.
"Between" needs a space in which a straight line looks like an even
progression to a person. This note records which space, and why not the
alternatives.

## What vogix2 takes

**Theme colors are sRGB.** Theme files hold `#rrggbb`, the encoding every
consumer (terminals, GTK, QML, CSS) takes. Decoding to linear light uses the
sRGB transfer function: `c / 12.92` below 0.04045, `((c + 0.055) / 1.055)^2.4`
above (`[[source: iec-61966-2-1]]`; the same function is written out in
`[[source: css-color-4]]` section 19, "Sample code for color conversions").

**Scales interpolate in Oklab.** Ottosson designed Oklab so that "blending two
colors should result in even transitions" and so that lightness, chroma and
hue "can be altered without affecting the other two" (`[[source:
ottosson-oklab]]`, "Motivation and derivation"). Both are exactly what a scale
needs: equal steps of the parameter read as equal steps of the color, and a
role keeps its hue from normal to bright. The conversion is two 3×3 matrices
around a cube root, public domain, with reference values published alongside
("Table of example XYZ and Oklab pairs"), which `scripts/test_vogix2.py`
reproduces.

**OkLCh is Oklab in polar form** (lightness, chroma, hue), used where a rule
talks about lightness or keeps hue and chroma fixed: deriving a bright end,
placing a base16 color, gamut mapping (`[[source: css-color-4]]` defines
`oklch()` over the same space).

## What vogix2 does not use

| space | why not |
|---|---|
| sRGB (gamma-encoded) | Straight lines are not perceptually even; the midpoint of a saturated pair goes dark and muddy. |
| linear sRGB | Physically correct mixing, perceptually uneven lightness steps. |
| HSL / HSV | Not perceptual: equal L in HSL differs wildly in perceived lightness across hues. |
| CIELAB / LCH | Works, but Oklab fixes CIELAB's hue non-linearity in blues, which Ottosson documents, and is simpler to implement. |
| HCT (Material) | Excellent and the inspiration (note E), but built on CAM16, far heavier to implement in every consumer, for a gain that matters at design time rather than for interpolating between two already-chosen colors. |

## Claims relied on

| claim | source | where |
|---|---|---|
| sRGB transfer function and its 0.04045 threshold | `[[source: css-color-4]]` | section 19, sample code |
| Oklab's forward and inverse matrices (2021-01-25) | `[[source: ottosson-oklab]]` | "Converting from linear sRGB to Oklab" |
| Oklab's reference XYZ/Oklab pairs | `[[source: ottosson-oklab]]` | "Table of example XYZ and Oklab pairs" |
| lightness, chroma and hue as orthogonal, even blends | `[[source: ottosson-oklab]]` | "Motivation and derivation of Oklab" |

## Gaps

- The IEC standard itself is `external` (copyright); the transfer function is
  quoted from CSS Color 4, which reproduces it.
