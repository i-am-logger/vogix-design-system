# Vogix Design System

> Functional colors for minimalist minds — ANSI-shaped, computed in between.

<img src="../assets/vogix_yoga.svg" width="100%" alt="The yoga theme: eight scales from −10 to +10, night and day">

This is the design system behind [Vogix](https://github.com/i-am-logger/vogix);
its color scheme is called `vogix`.
A theme is **16 colors, one per ANSI slot, named by role**. Every other color
is computed from them: each of the 8 colors gets a scale running from the
background, through the color, to its bright — the same result in every
consumer.

This page states the rules. [examples.md](examples.md) shows every rule
applied with numbers, all computed by the reference implementation
(`scripts/vogix.py`); [research/](research/) holds the evidence and the
decision register.

## 1. Functional, not decorative

A color is used only when it tells the user something: an error, a success,
the active item, a link. Structure — borders, file types, decoration — stays
in the neutral background/foreground scales. The **role** of a slot is fixed;
the **hue** that fills it is the theme's editorial and cultural choice:
`yoga` paints success green and danger red, `aikido` (the Japanese
convention) paints success red and danger green. Same roles, opposite hues.

Ask of every colored element: **does this color communicate status, state, or
information the user needs?** If not, use the background or foreground scale.

## 2. The 16 slots

Slot n is ANSI color n; slot n+8 is its bright variant.

| ANSI | vogix | ANSI | vogix | use |
|---|---|---|---|---|
| 0 | `background` | 8 | `background-bright` | surfaces, from the main background up to comments and subtle text |
| 1 | `danger` | 9 | `danger-bright` | errors, destructive actions, critical alerts |
| 2 | `success` | 10 | `success-bright` | success, completion, additions |
| 3 | `warning` | 11 | `warning-bright` | warnings, pending changes, rising load |
| 4 | `link` | 12 | `link-bright` | links, interactive elements, primary actions |
| 5 | `highlight` | 13 | `highlight-bright` | focus, highlighted content, secondary actions |
| 6 | `active` | 14 | `active-bright` | the current selection, the active element |
| 7 | `foreground` | 15 | `foreground-bright` | text, from body text up to the brightest emphasis |

A terminal given these 16 colors in ANSI order is themed correctly with no
further configuration.

## 3. Theme files

`<theme>/night.toml` (dark) and `<theme>/day.toml` (light):

```toml
# Yoga theme - night variant
# Scheme: vogix

polarity = "dark"            # "dark" for night.toml, "light" for day.toml

[colors]
background        = "#232020"  # ANSI 0
danger            = "#f0635a"  # ANSI 1
# … all 16 slots, lowercase #rrggbb
foreground-bright = "#f7f4ee"  # ANSI 15
```

All 16 slots are required: a theme states its colors.

## 4. Scales

Each of the 8 colors (ANSI 0–7) has a **scale** running through three stored
colors — `background`, the color, and its bright (ANSI n+8) — with levels
**−10 … 0 … +10**. 10 steps per side is the default; a consumer may choose
another step count *s*, giving levels −*s* … +*s*.

```
−10 ················· 0 ················· +10
background          normal (ANSI n)      bright (ANSI n+8)
     tints: fills, the dark half of a blink     emphasis
```

- **Level 0** is the color, **+*s*** its bright, **−*s*** the theme's
  `background`. All three are the theme's own colors, exactly.
- **Level j** is the point |j|/*s* along the straight line from the color
  toward its bright (j > 0) or toward the background (j < 0), in **Oklab**,
  converted to sRGB, gamut-mapped, and rounded to `#rrggbb`
  ([section 9](#9-exact-computation) gives every detail).
- For the background scale itself the lower half is the background.
- Levels below 0 are **tints**, below the text contrast bar by design: use them
  for fills (a diff line's background, a tinted selection, an error banner),
  never for text.

Why these choices:

- **Oklab** makes equal steps look equal and keeps a role's hue from end to
  end ([note A](research/notes/a-color-spaces.md)).
- **Gamut mapping** follows CSS Color 4's binary search with local MINDE:
  hold lightness and hue, reduce chroma until displayable, accepting a result
  within one JND (deltaEOK 0.02) ([note C](research/notes/c-gamut-mapping.md)).
- **Any step count.** Fewer steps sample the same lines more coarsely. Past
  the largest 8-bit channel distance between two ends, adjacent levels repeat
  a hex value; that is the output's precision, not the model's.

### Animation

Animations step through the levels, one level per frame, so every theme
animates identically. Each is defined as one loop period; played on repeat it
is seamless:

- **pulse**: 0, +1 … +10 … +1 (20 frames) — the text stays readable and glows;
- **blink**: −10 … 0 … +10 … −9 (40 frames) — the text fades into the
  background and flares to bright.

At 60 frames per second a pulse period is a third of a second and a blink
period two thirds. Keep repeating blinks at three per second or fewer
(WCAG 2.1 success criterion 2.3.1).

### Size of a palette

A theme file stores 16 colors. Each of the 8 colors (ANSI 0–7) has 20 levels
around it — −10 … −1 below, +1 … +10 above, where +10 is its bright
(ANSI 8–15) — so 21 colors per scale counting the color itself:

| input | colors in the input | used as vogix slots | slots computed | levels per color | total vogix colors |
|---|---|---|---|---|---|
| vogix theme | 16 | 16 | 0 | 20 | **168** |
| ansi16 | 16 | 16 | 0 | 20 | **168** |
| base16 | 16 | 4 greys + roles placed at 0 | the 6 brights + the normal of every role placed above 0 | 20 | **168** |
| base24 | 24 | 16 | 0 | 20 | **168** |

168 = 8 colors × 21 (the color and its 20 levels). Every color's −10 is the
same `background`, and the background's own lower half is the background, so
some of the 168 names share a hex value.

## 5. Bright means more prominent

On a dark theme bright is lighter; on a light theme, darker. Either way a
bright end is further from the background than its normal, in Oklab lightness
and in WCAG contrast.

When an importer must derive a missing end, it keeps the color's Oklab hue
and chroma and moves its lightness **one third of the remaining way** to white
(dark) or black (light), then gamut-maps (which may lower its chroma).

## 6. Legibility

Every stored color has a contrast bar on `background` (WCAG 2.1,
[note B](research/notes/b-contrast.md)):

| slot | bar | why |
|---|---|---|
| `foreground`, `foreground-bright`, every role and its bright | **4.5:1** | text (WCAG AA) |
| `background-bright` | **3:1** | subtle text such as comments (WCAG's bar for large text and UI) |

and every bright must be more prominent than its normal: further from the
background in lightness and in contrast.

**Theme files are never rewritten.** A theme states its colors as designed.
When a palette — a vogix theme or an import — misses a bar, the consumer
either **accepts it as is** and warns about each shortfall, or **corrects** it
at runtime:

1. each color below its bar moves away from the background — same hue and
   chroma, lightness toward white (dark theme) or black (light theme) — by the
   smallest amount that reaches the bar;
2. then each bright that is no longer more prominent than its normal is
   re-derived from the normal with the bright rule of section 5.

`background` is never changed. Scales and levels are computed from the
corrected palette.

A consumer also **warns**, without correcting, when colors that must be told
apart are closer than two JND (deltaEOK 0.04): the six roles from each other
and from `foreground`, and any color from its bright. Which one should move is
a design decision, so nothing is moved.

This repository's own themes are audited (`scripts/audit-themes.py`): they
must meet the text bars, bright-over-normal and grey ordering
(`background` → `background-bright` → `foreground` → `foreground-bright`),
and the audit warns — with the corrected color — where `background-bright`
is below 3:1.

## 7. Importing other schemes

Every foreign slot goes to the vogix slot of its ANSI number
([note D](research/notes/d-scheme-shapes.md)). Hue-named slots take the
conventional role: red → danger, green → success, yellow → warning,
blue → link, magenta → highlight, cyan → active.

| ANSI | vogix | ansi16 | base16 | base24 |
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

**ansi16 and base24** give both ends of every scale; nothing is computed.

**base16** gives one color per role, and it may belong anywhere on the role's
scale — the normal end, the bright end, or a level between. The whole palette
places it:

1. The palette's eight greys, `base00` → `base07`, are its lightness ruler.
   The role color's Oklab lightness measured along that span, clamped, gives
   its level, 0 to +10. Placement is always in tenths, whatever step count a
   consumer renders, so a base16 theme imports to one set of 16 colors.
2. Both ends are built — the given color's hue and chroma, under the bright
   rule of section 5, gamut-mapped — so that level is the given color. The
   rows marked *built* above, and the normal of any role placed above 0, are
   computed; the given color itself is kept exactly.
3. **Guard:** the normal is text, so if that would leave the normal below
   4.5:1 on the background, the level moves toward 0 until it passes, or
   reaches 0, where the given color is the normal itself — and a shortfall
   left then is handled by section 6.

`base01`, `base02`, `base04` and `base06` are greys between the ANSI greys;
the scheme does not store them — they are computed levels of the grey scales at
runtime. `base09` and `base0F` have no ANSI number and are dropped.
base24's `base10` and `base11` ("Darker Background", "The Darkest
Background") are dropped too: base24's own guide falls both back to `base00`
and gives them no terminal color, and `base00` stays the background.

## 8. Using the colors

Terminal emulators get the 16 colors in ANSI order. Applications configured
directly use role names and levels, for example:

- **btop** — borders `background-bright`; text `foreground`; CPU load from
  `foreground` through `warning` to `danger`; selection `active`.
- **git diff** — added `success`, removed `danger`, changed `warning`; a
  changed line's background a low tint of the same color (for example
  `danger−8`).
- **eza / ls** — permission errors `danger`, broken links `warning`; file
  types stay in the foreground scale.
- **alerts** — an error that needs attention pulses `danger`; one that needs
  action now blinks it.

## 9. Exact computation

An implementation must reproduce `docs/conformance/vectors.json` exactly
(hex values exactly, floats to within 1e-6). Everything that affects a hex
value:

1. **Hex in.** `#rrggbb` → each channel / 255.
2. **sRGB ⇄ linear.** Decode: c / 12.92 if c ≤ 0.04045, else
   ((c + 0.055) / 1.055)^2.4. Encode: 12.92·c if c ≤ 0.0031308, else
   1.055·c^(1/2.4) − 0.055 (sign preserved for negative values).
3. **Linear sRGB ⇄ Oklab** with Ottosson's linear-sRGB matrices
   ([note A](research/notes/a-color-spaces.md)), not a route through XYZ. The
   cube root keeps the sign.
4. **OkLCh**: C = √(a² + b²), h = atan2(b, a) in degrees, mod 360.
5. **Interpolation**: component-wise in Oklab, never in OkLCh.
6. **Gamut mapping** (CSS Color 4 §14.2.2, binary search with local MINDE):
   L ≥ 1 → white; L ≤ 0 → black; in gamut when every encoded channel is within
   [−1e-6, 1 + 1e-6], then clamped to [0, 1]; otherwise search chroma with
   JND 0.02 (deltaEOK) and epsilon 0.0001, returning the clipped color.
7. **Hex out.** Each channel ⌊v·255 + 0.5⌋, clamped to 0 … 255, lowercase.
8. **Levels**: t = |j| / s; t = 0 and t = 1 return the stored colors verbatim.
9. **Bright rule**: T = 1 on a dark theme, 0 on a light one; bright lightness
   = L + (T − L)/3 at the normal's hue and chroma, then steps 4, 6, 7.
10. **base16 placement**: polarity is dark when `base00`'s Oklab L is below
    `base05`'s. t = (L − L₀₀)/(L₀₇ − L₀₀) clamped to [0, 1] (0 if the span is
    0); level j = ⌊10·t + 0.5⌋. With s = (j/10)/3: normal lightness
    Lₙ = (L − T·s)/(1 − s) clamped to [0, 1], bright Lₙ + (T − Lₙ)/3, both at
    the given color's hue and chroma, steps 4, 6, 7; at j = 0 the normal is
    the given color, at j = 10 the bright is. The guard compares the built
    normal's hex with `background` by WCAG 2.1 contrast.
11. **Contrast**: WCAG 2.1 relative luminance 0.2126 R + 0.7152 G + 0.0722 B
    over decoded channels; ratio (L₁ + 0.05)/(L₂ + 0.05).
12. **Correction** (section 6): the far extreme T is 1 when `background`'s
    Oklab L is below 0.5, else 0. Bisect f in [0, 1], moving lightness to
    L + (T − L)·f at the color's hue and chroma (steps 4, 6, 7), until
    hi − lo ≤ 1e-4, keeping the smallest f whose hex reaches the bar; the
    result is the hex at hi. Slots are corrected in ANSI order, then brights
    re-derived (step 9) where not more prominent in both lightness and
    contrast.
