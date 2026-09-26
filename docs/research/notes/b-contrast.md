# B — contrast

> **Group:** B · **Sources:** `[[source: wcag21]]`, `[[source: material-contrast]]` · **Status:** settled

## Why this note exists

vogix2 promises that every color meant for text is legible on the
background, and that "bright" means *more* prominent, never less. Both need a measure.

## What vogix2 takes

**WCAG 2.1 contrast ratio.** Relative luminance is
`0.2126 R + 0.7152 G + 0.0722 B` over linearised sRGB channels, and the ratio
is `(L1 + 0.05) / (L2 + 0.05)` with L1 the lighter, ranging 1:1 to 21:1
(`[[source: wcag21]]`, definitions "relative luminance" and "contrast ratio").

**The bar is 4.5:1** — WCAG's AA minimum for normal text — for the foreground
pair and for every role, normal and bright, on the background
(`scripts/audit-themes.py`). A role color in vogix2 is text-bearing (an error
message is text), so it is held to the text bar, not the 3:1 bar for UI
components.

**`background-bright` is held to 3:1.** It carries comments and subtle text,
so it has a bar, set at WCAG's 3:1 for large text and UI rather than 4.5:1,
so it stays clearly below the foreground.

**Shortfalls are corrected at runtime, not in the theme.** A consumer accepts
a palette as is (with warnings) or moves each short color just far enough
away from the background, keeping hue and chroma (spec section 6).

**Tints are exempt.** Levels below 0 run from the background to the color and
are below the text bar by design; the spec restricts them to fills, never
text, so the audit holds only the 16 stored colors to 4.5:1.

**"Bright" is judged by both measures.** A bright end must be further from the
background than its normal in Oklab lightness *and* have a higher WCAG ratio.
The first is the perceptual claim; the second keeps it honest where Oklab
lightness and luminance disagree at the same lightness across hues.

## Why not only Oklab lightness

Material ties contrast to tone (L*), because "contrast ratio is calculated
using XYZ's Y. When linearized to match human perception, Y becomes HCT's tone
and L*a*b*'s L*" (`[[source: material-contrast]]`, class comment). Oklab's L is
close to that but not identical, so vogix2 measures contrast with WCAG itself
rather than inferring it from lightness.

## Gaps

- APCA (the WCAG 3 draft measure) is not used: it is a draft and not yet
  stable. Revisit when WCAG 3 is a Recommendation.
