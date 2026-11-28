# Vogix Design System

<img src="../assets/vogix_yoga.svg" width="100%" alt="The yoga theme: eight scales from −10 to +10, night and day">

This is the design system of [Vogix](https://github.com/i-am-logger/vogix). It
defines the `vogix` color scheme: a theme is **16 colors, one per ANSI slot,
named by role**, and every other color is computed from them, with the same
result in every consumer.

This page is the specification. [examples.md](examples.md) applies each rule
with numbers computed by the reference implementation (`scripts/vogix.py`);
[research/](research/) holds the evidence and the decision register;
[conformance/vectors.json](conformance/vectors.json) is what an
implementation must reproduce (section 10).

Version: **1.0.0-unstable.4**.

## 1. Principles

- **Functional, not decorative.** A color is used only when it tells the user
  something: an error, a success, the active item, a link. Structure —
  borders, file types, decoration — stays in the background and foreground
  scales. Ask of every colored element: *does this color communicate status,
  state, or information the user needs?*
- **Roles, not hues.** A slot's role is fixed; the hue that fills it is the
  theme's choice. `yoga` paints success green and danger red; `aikido` paints
  success red and danger green.
- **Never color alone.** Color reinforces meaning and never carries it alone
  (WCAG 2.1 success criterion 1.4.1, `[[source: wcag21]]`): an error also has
  a message, an added line also has a `+`.
- **Stated, then computed.** A theme states 16 colors. Every other color is
  computed from them by the rules below, identically in every consumer.

## 2. Slots

A theme has 16 slots. Slot n (0–7) is a **color**, named by its **role**;
slot n + 8 is that color's **bright**. The six roles from `danger` to
`active` are the **functional roles**; `background` and `foreground` carry
structure.

| ANSI | slot | ANSI | slot | use |
|---|---|---|---|---|
| 0 | `background` | 8 | `background-bright` | surfaces; comments and subtle text |
| 1 | `danger` | 9 | `danger-bright` | errors, destructive actions, critical alerts |
| 2 | `success` | 10 | `success-bright` | success, completion, additions |
| 3 | `warning` | 11 | `warning-bright` | warnings, pending changes, rising load |
| 4 | `link` | 12 | `link-bright` | links, interactive elements, primary actions |
| 5 | `highlight` | 13 | `highlight-bright` | focus, highlighted content, secondary actions |
| 6 | `active` | 14 | `active-bright` | the current selection, the active element |
| 7 | `foreground` | 15 | `foreground-bright` | text, from body text to the strongest emphasis |

A terminal given these 16 colors in ANSI order is themed correctly with no
further configuration.

## 3. Theme files

Each theme is a directory with `night.toml` (dark) and `day.toml` (light):

```toml
# Yoga theme - night variant
# Scheme: vogix

polarity = "dark"

[colors]
background        = "#232020"  # ANSI 0
danger            = "#f0635a"  # ANSI 1
success           = "#6cc06c"  # ANSI 2
warning           = "#e6a23c"  # ANSI 3
link              = "#6aa0e6"  # ANSI 4
highlight         = "#c98be0"  # ANSI 5
active            = "#5ec8d8"  # ANSI 6
foreground        = "#a89c90"  # ANSI 7
background-bright = "#746960"  # ANSI 8
danger-bright     = "#ff9085"  # ANSI 9
success-bright    = "#88dd87"  # ANSI 10
warning-bright    = "#ffbc59"  # ANSI 11
link-bright       = "#89c0ff"  # ANSI 12
highlight-bright  = "#e7a7ff"  # ANSI 13
active-bright     = "#78e0f1"  # ANSI 14
foreground-bright = "#f7f4ee"  # ANSI 15
```

- All 16 slots are required, as lowercase `#rrggbb`. Comments are free-form.
- A palette is **dark** when `background` is darker than `foreground` in
  Oklab lightness (section 4), otherwise **light**. This is the only
  definition of dark and light in the system. `polarity` is required and must
  agree with it; `night.toml` is dark and `day.toml` light.
- Theme files are the design as authored and are never rewritten by a
  consumer (section 6).

## 4. Scales and levels

Each of the 8 colors has a **scale** through three stored colors: the
`background`, the color, and the color's bright. Its **levels** run from −10
to +10 (the default step count *s* = 10; a consumer may choose another *s*,
giving levels −*s* … +*s*):

```
−10 ················· 0 ················· +10
background          the color (ANSI n)   its bright (ANSI n + 8)
        tints                                   emphasis
```

- **Level 0** is the color itself, also called its **normal**; **+*s*** is
  its bright; **−*s*** is `background` (on every scale but the background's
  own). These three are the stored colors, exactly.
- **Level j** is the point |j| / *s* along the straight line from the color
  toward its bright (j > 0) or toward `background` (j < 0), computed in
  **Oklab** — a perceptual color space in which equal distances look equally
  different ([note A](research/notes/a-color-spaces.md)) — then gamut-mapped
  to sRGB and rounded to `#rrggbb`.
- **The background scale** has `background` at level 0 and
  `background-bright` at +*s*; level j > 0 is j / *s* along that line, as on
  every scale. Below 0 it runs toward the near extreme of the declared
  `polarity` (section 3): black on a dark palette, white on a light one.
  Level j < 0 is 0.5 · |j| / *s* along that line, so −*s* is half way:
  **sunken** surfaces such as wells, inputs and gutters. Before rounding the
  21 levels are monotonic in Oklab lightness; after rounding, levels −3 … +*s*
  are distinct hex in every theme, and a lower level repeats its neighbour
  only where the two are less than one 8-bit code apart. Distinct hex is
  promised, not one JND per step.
- **Naming.** A level is written as the color's slot name with the level in
  brackets, signed unless it is 0: `danger[-8]`, `danger[0]`, `danger[+3]`.
  `danger[0]` is `danger`, and `danger[+10]` is `danger-bright` at the default
  step count; `background[0]` is `background`. Levels count in the
  consumer's step count. Only the 8 colors take a level; `danger-bright[+1]`
  is not a name.
- Levels below 0 are **tints** for fills: a diff line's background, a tinted
  selection, an error banner. Their contrast is not guaranteed, so they are
  never used for static text.

Distances between colors are measured as **deltaEOK**, the Euclidean distance
in Oklab. One **just-noticeable difference (JND)** is a deltaEOK of 0.02.
**Gamut mapping** follows CSS Color 4's binary search with local MINDE
(minimum deltaE): hold lightness and hue, reduce chroma until the color is
displayable, accepting a result within one JND
([note C](research/notes/c-gamut-mapping.md)).

A different step count samples the same lines: the levels of *s* = 5 are the
even levels of *s* = 10. With many steps, adjacent levels can round to the
same `#rrggbb`; that is the precision of 8-bit output, not of the model.

**Size of a palette.** Each of the 8 colors has 20 levels around it at the
default step count, so 21 colors per scale counting the color itself:

| input | colors in the input | taken directly | computed | total |
|---|---|---|---|---|
| vogix theme | 16 | 16 | — | **168** |
| ansi16 | 16 | 16 | — | **168** |
| base16 | 16 | the 4 greys, and each functional role's color where placed at 0 or +10 | the rest of the 16 (section 8) | **168** |
| base24 | 24 | 16 | — | **168** |

168 = 8 × 21. The −10 of the 7 role scales is the same `background`, which
is also the background scale's level 0, so the 168 hold that one color 8
times. The background scale's own −10 is half way to the near extreme.

## 5. The bright rule

On a dark palette bright is lighter; on a light palette, darker. Either way a
bright is more prominent than its normal: further from `background` in Oklab
lightness and higher in contrast (section 6).

When a bright has to be computed — a base16 import (section 8) or a
correction (section 6) — it keeps the normal's Oklab hue:

- **Dark palette:** the normal's chroma, its lightness moved **one third of
  the remaining way** to white, then gamut-mapped, which may lower its chroma.
- **Light palette:** more prominent through **chroma, not darkness**, since a
  dark warm color reads brown. The bright is 0.020 … 0.050 darker in Oklab
  lightness and gains the chroma that puts it two JND from the normal: the
  first darkening, in steps of 0.001, whose color is inside the sRGB gamut and,
  rounded, is lower in luminance than the normal and still two JND from it.
  If none is, it is 0.05 darker at the normal's chroma, gamut-mapped.
- **Warm floor:** in a light palette no functional role's normal or bright
  with a warm hue (35° … 110°, chroma ≥ 0.05) is darker than lightness 0.40;
  the themes meet it as authored.

## 6. Legibility

Every stored color except `background` has a contrast bar on `background`,
measured as the WCAG 2.1 contrast ratio ([note B](research/notes/b-contrast.md)):

| slot | bar | why |
|---|---|---|
| `foreground`, `foreground-bright`, each functional role and its bright | **4.5:1** | text (WCAG AA) |
| `background-bright` | **3:1** | comments and subtle text (WCAG's bar for large text and user-interface components) |

A consumer given a palette — a vogix theme or an import — that misses a bar
never rejects it. It either **accepts it as is** and warns about each
shortfall, or **corrects it at runtime**:

1. Each slot below its bar, in ANSI order, keeps its hue and chroma and moves
   its lightness toward white (dark palette) or black (light palette) by the
   smallest amount that reaches the bar. If even white or black misses the
   bar, that extreme is used and the shortfall is reported.
2. Then each bright that is no longer more prominent than its corrected
   normal is replaced by the bright rule (section 5) applied to that normal.
3. `background` is never changed. Scales and levels are computed from the
   corrected palette.

A consumer also **warns**, without correcting, when colors that must be told
apart are closer than two JND: the six functional roles from each other and
from `foreground`, and each color other than `background` from its bright.
Which color should move is a design decision, so nothing is moved.

This repository's own themes meet every bar as authored, checked by
`scripts/audit-themes.py`: the 4.5:1 and 3:1 bars, `background` →
`background-bright` → `foreground` → `foreground-bright` moving away from the
background, every bright more prominent than its normal, two JND between the
colors that must be told apart, and the right polarity.

## 7. Motion

Animations step through a scale's levels, one level per frame, so every theme
animates identically. Each is defined as one loop period; played on repeat it
is seamless:

- **pulse**: levels 0, +1 … +*s* … +1 (2*s* frames) — the text stays
  readable and glows;
- **blink**: levels −*s* … 0 … +*s* … −*s* + 1 (4*s* frames) — the text fades
  into the background and flares to bright.

A frame's duration is the consumer's choice. At 60 frames per second and
*s* = 10, a pulse period is 1/3 s and a blink period 2/3 s. Choose a frame
duration that keeps each animation at three periods per second or fewer:
at least 1/60 s per frame for a pulse and 1/120 s for a blink at *s* = 10
(WCAG 2.1 success criterion 2.3.1, `[[source: wcag21]]`).

## 8. Importing other schemes

Every foreign slot with an ANSI number from 0 to 15 goes to the vogix slot of
that number ([note D](research/notes/d-scheme-shapes.md)). Hue-named slots
take the conventional role: red → danger, green → success, yellow → warning,
blue → link, magenta → highlight, cyan → active.

| ANSI | slot | ansi16 | base16 | base24 |
|---|---|---|---|---|
| 0 | background | color00 | base00 | base00 |
| 1 | danger | color01 | base08 | base08 |
| 2 | success | color02 | base0B | base0B |
| 3 | warning | color03 | base0A | base0A |
| 4 | link | color04 | base0D | base0D |
| 5 | highlight | color05 | base0E | base0E |
| 6 | active | color06 | base0C | base0C |
| 7 | foreground | color07 | base05 | base05 |
| 8 | background-bright | color08 | base03 | base03 |
| 9 | danger-bright | color09 | *built* | base12 |
| 10 | success-bright | color10 | *built* | base14 |
| 11 | warning-bright | color11 | *built* | base13 |
| 12 | link-bright | color12 | *built* | base16 |
| 13 | highlight-bright | color13 | *built* | base17 |
| 14 | active-bright | color14 | *built* | base15 |
| 15 | foreground-bright | color15 | base07 | base07 |

**ansi16 and base24** give all 16 slots; nothing is computed.

**base16** gives one color per functional role and does not say where on the
role's scale it sits. The palette places it:

1. The span from `base00` to `base07` is the palette's lightness ruler. The
   role color's Oklab lightness along it, clamped, gives its level from 0 to
   +10, in tenths whatever step count a consumer renders.
2. Both ends are built at the given color's hue and chroma under the bright
   rule (section 5), gamut-mapped, so that level j lands on the given color —
   exactly, unless gamut mapping or 8-bit rounding of the ends moves it
   slightly. At level 0 the given color is the normal; at +10 it is the
   bright.
3. **Guard:** while the level is above 0 and the built normal is below 4.5:1
   on `background`, the level decreases by one and both ends are rebuilt. A
   shortfall left at level 0 is handled by section 6.

base16's `base01`, `base02`, `base04` and `base06` are greys between the ANSI
greys and have no slot; a consumer that needs such a grey uses a level of the
background or foreground scale. `base09` and `base0F` sit outside ANSI 0–15
(base16 numbers them 16 and 17) and are dropped. base24's `base10` and
`base11` ("Darker Background", "The Darkest Background") have no ANSI number
and are dropped; `base00` stays `background`.

## 9. Usage

Terminal emulators take the 16 colors in ANSI order. Applications configured
directly use slot names and levels, for example:

- **btop** — borders `background-bright`; text `foreground`; CPU load
  `foreground` below 50 %, `warning` below 80 %, `danger` above; the selected
  process `active`.
- **git diff** — added lines `success`, removed `danger`, changed `warning`;
  a changed line's background a low tint of the same color, such as
  `danger[-8]`.
- **eza / ls** — permission errors `danger`, broken links `warning`; file
  types stay in the foreground scale.
- **alerts** — an error that needs attention pulses `danger`; one that needs
  action now blinks it.

## 10. Conformance and exact computation

A conforming consumer:

1. reproduces [`docs/conformance/vectors.json`](conformance/vectors.json):
   hex values exactly, floats within 1e-6;
2. applies the legibility bars of section 6, in accept or correct mode, and
   warns about every shortfall that remains. A **shortfall** is
   [slot, contrast ratio, bar] for each of slots 1 … 15, in ANSI order, whose
   unrounded ratio is below its bar; in correct mode, those left after
   correction — including an unreachable bar and a re-derived bright below
   its bar;
3. warns about every pair closer than two JND (section 6).

All arithmetic is IEEE-754 double precision, with every constant exactly as
printed in its source. Every step that affects a hex value:

1. **Hex in.** `#rrggbb` or `rrggbb`, either case; each channel / 255.
2. **sRGB ⇄ linear** (`[[source: css-color-4]]` section 19). Decode: c / 12.92
   if |c| ≤ 0.04045, else sign(c)·((|c| + 0.055) / 1.055)^2.4. Encode:
   12.92·c if |c| ≤ 0.0031308, else sign(c)·(1.055·|c|^(1/2.4) − 0.055).
3. **Linear sRGB ⇄ Oklab** with Ottosson's linear-sRGB matrices
   (`[[source: ottosson-oklab]]`), not a route through XYZ. The cube root
   keeps the sign.
4. **OkLCh**: C = √(a² + b²), h = atan2(b, a) in degrees, mod 360.
5. **Interpolation** is component-wise in Oklab, never in OkLCh. Each
   interpolated point is converted to OkLCh (step 4) and gamut-mapped
   (step 6).
6. **Gamut mapping** (`[[source: css-color-4]]` section 14.2.2): L ≥ 1 gives
   white and L ≤ 0 black. A color is in gamut when every encoded channel lies
   in [−1e-6, 1 + 1e-6] — in every test, including inside the search — and an
   in-gamut result is clamped to [0, 1]. Otherwise, clip the color; if the
   deltaEOK between the clipped color (converted back through steps 2–3) and
   the original is below 0.02, return the clipped color. Otherwise follow the
   CSS Color 4 pseudocode exactly: binary search on chroma from 0 to the
   original chroma with the `min_inGamut` flag, JND 0.02, epsilon 0.0001, the
   early return when JND − E < epsilon, and the last clipped color as the
   result.
7. **Hex out.** Each channel ⌊v·255 + 0.5⌋, clamped to 0 … 255, lowercase.
8. **Levels**: t = |j| / *s*, from the color toward `background` (j < 0) or
   its bright (j > 0). For the background scale, j > 0 is t = j / *s* from
   `background` to `background-bright`, and j < 0 is t = 0.5 · |j| / *s*
   from `background` toward the near extreme of the declared `polarity`
   (black `#000000` for dark, white `#ffffff` for light; never guessed from
   the hex). t = 0 and t = 1 return the stored colors verbatim.
9. **Bright rule**: on a dark palette the bright's lightness is
   L + (1 − L)/3 at the normal's hue and chroma, then steps 6 and 7. On a
   light palette, for i = 20, 21 … 50 and d = i/1000, the candidate is
   (L − d, C + √max(0, 0.04² − d²), h) in OkLCh; the first whose linear sRGB
   is within [−1e-6, 1 + 1e-6] on every channel and whose hex (step 7) has
   lower relative luminance than the normal and a deltaEOK of at least 0.04
   from it is the bright. If none is, (L − 0.05, C, h), then steps 6 and 7.
10. **base16 placement**: polarity by section 3 (`base00` against `base05`).
    On a light palette (c the given color at OkLCh (L, C, h), t = j/10) the
    normal's lightness is found by bisection on [L, min(1, L + 0.06)], 64
    halvings: at the midpoint m, n is (m, C, h) by steps 6 and 7, and if
    m + t·(L_b − m) < L, with L_b the lightness of bright(n)'s hex, the lower
    end becomes m, else the upper end does. The normal is (lower end, C, h),
    then steps 6 and 7; the bright is rebuilt from the normal's hex. The rest
    of this step is the dark palette's.
    t = (L − L₀₀)/(L₀₇ − L₀₀), clamped to [0, 1], or 0 when L₀₇ = L₀₀; level
    j = ⌊10·t + 0.5⌋. With k = (j/10)/3, the normal's lightness is
    Lₙ = (L − T·k)/(1 − k), clamped to [0, 1], and the bright's
    Lₙ + (T − Lₙ)/3, both from these floats at the given color's hue and
    chroma, then steps 6 and 7. At j = 0 the normal is the given color; at
    j = 10 the bright is. Guard: while j > 0 and the built normal's hex is
    below 4.5:1 on `background`, j ← j − 1 and both ends are rebuilt. The
    reported level is the final j.
11. **Contrast**: WCAG 2.1 relative luminance 0.2126 R + 0.7152 G + 0.0722 B
    over decoded channels; ratio (L₁ + 0.05)/(L₂ + 0.05) with L₁ the larger.
    A color reaches a bar when its unrounded ratio is ≥ the bar.
12. **Correction** (section 6): a color that reaches its bar is returned
    unchanged. Otherwise, with T as in step 9: lo = 0, hi = 1; while
    hi − lo > 1e-4: mid = (lo + hi)/2; if the color at lightness
    L + (T − L)·mid (its hue and chroma, steps 6–7) reaches the bar, hi = mid,
    else lo = mid. The result is the color at hi. Slots are corrected in ANSI
    order. Then, for n = 1 … 7, if the bright is not both further from
    `background` than the corrected normal in lightness (in the direction of
    T) and higher in contrast, it is replaced by the bright rule (step 9)
    applied to the corrected normal; a replaced bright is not corrected again.
13. **Distinguishable pairs**: every pair of `danger`, `success`, `warning`,
    `link`, `highlight`, `active`, `foreground` in ANSI order (lower first),
    then each of ANSI 1 … 7 with its bright. A pair is reported when the
    deltaEOK of the two hex colors is below 0.04.
14. **Animation**: a pulse is levels 0 … *s* … 1 and a blink −*s* … *s* …
    −(*s* − 1), one level per frame (section 7).
15. **Names**: a slot name, or one of the 8 color names followed by
    `[0]` or `[` sign digits `]` with a sign (`+` or `−` written as ASCII
    `-`) and no leading zero, resolves to that level (step 8).
