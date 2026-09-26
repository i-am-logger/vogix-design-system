# vogix2 Design System

> Functional colors for minimalist minds — ANSI-shaped, computed in between.

<img src="../assets/vogix2_yoga.svg" width="100%" alt="The yoga theme: eight scales from −10 to +10, night and day">

vogix2 is the design system behind [Vogix](https://github.com/i-am-logger/vogix).
A theme is **16 colors, one per ANSI slot, named by role**. Between each
role's normal color and its bright color, a consumer computes as many levels
as it needs — 8, 16, 256 — with the same result everywhere.

This page states the rules. [examples.md](examples.md) shows every rule
applied with numbers, all computed by the reference implementation
(`scripts/vogix2.py`); [research/](research/) holds the evidence and the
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

| ANSI | vogix2 | ANSI | vogix2 | use |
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
# Scheme: vogix2

polarity = "dark"            # "dark" for night.toml, "light" for day.toml

[colors]
background        = "#232020"  # ANSI 0
danger            = "#f0635a"  # ANSI 1
# … all 16 slots, lowercase #rrggbb
foreground-bright = "#f7f4ee"  # ANSI 15
```

All 16 slots are required: a theme states its colors.

## 4. Scales

Each of the eight ANSI pairs is a **scale** with levels **−10 … 0 … +10**
(10 steps per side by default; a consumer may choose another step count):

```
−10 ················· 0 ················· +10
background          normal (ANSI n)      bright (ANSI n+8)
     tints: fills, the dark half of a blink     emphasis
```

- **Level 0** is the slot's normal color, **+10** its bright, **−10** the
  theme's `background`. All three are the theme's own colors, exactly.
- **Level j** between them is the point j/10 along the straight line from
  normal toward bright (j > 0) or toward background (j < 0), in **Oklab**,
  converted to sRGB, gamut-mapped, and rounded to `#rrggbb`.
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
animates identically:

- **pulse**: 0 → +10 → 0 (21 frames) — the text stays readable and glows;
- **blink**: −10 → +10 → −10 (41 frames) — the text fades into the background
  and flares to bright.

At 60 frames per second a pulse takes about a third of a second and a blink
about two thirds. Keep repeating blinks at three per second or fewer
(WCAG 2.1 success criterion 2.3.1).

### Size of a palette

A theme file stores 16 colors. Each of the 8 normal colors (ANSI 0–7) has
20 levels around it — −10 … −1 below, +1 … +10 above, where +10 is its
bright (ANSI 8–15):

| input | colors in the input | used as vogix2 slots | slots computed | levels per color | total vogix2 colors |
|---|---|---|---|---|---|
| vogix2 theme | 16 | 16 | 0 | 20 | **168** |
| ANSI | 16 | 16 | 0 | 20 | **168** |
| base16 | 16 | 10 | 6 (the brights) | 20 | **168** |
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
(dark) or black (light), then gamut-maps. The inverse gives a normal end from
a bright one.

## 6. Legibility

Every theme is audited (`scripts/audit-themes.py`):

- `background` → `background-bright` → `foreground` → `foreground-bright`
  move steadily away from the background in lightness;
- `foreground`, `foreground-bright`, and every role, normal and bright, reach
  WCAG 2.1 AA text contrast, **4.5:1**, on `background`
  ([note B](research/notes/b-contrast.md));
- every bright is more prominent than its normal.

## 7. Importing other schemes

Every foreign slot goes to the vogix2 slot of its ANSI number
([note D](research/notes/d-scheme-shapes.md)). Hue-named slots take the
conventional role: red → danger, green → success, yellow → warning,
blue → link, magenta → highlight, cyan → active.

| ANSI | vogix2 | ansi16 | base16 | base24 |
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
| 9 | danger-bright | color09 | *placed* | base12 |
| 10 | success-bright | color10 | *placed* | base14 |
| 11 | warning-bright | color11 | *placed* | base13 |
| 12 | link-bright | color12 | *placed* | base16 |
| 13 | highlight-bright | color13 | *placed* | base17 |
| 14 | active-bright | color14 | *placed* | base15 |
| 15 | foreground-bright | color15 | base07 | base07 |

**ansi16 and base24** give both ends of every scale; nothing is computed.

**base16** gives one color per role, and it may belong anywhere on the role's
scale — the normal end, the bright end, or a level between. The whole palette
places it:

1. The palette's eight greys, `base00` → `base07`, are its lightness ruler.
   The role color's Oklab lightness measured along that span, clamped, gives
   its level, 0 to +10.
2. Both ends are built — same hue and chroma, under the bright rule of
   section 5 — so that level is the given color.
3. **Guard:** the normal is text, so if that would leave the normal below
   4.5:1 on the background, the level moves toward 0 until it passes, or
   reaches 0, where the given color is the normal itself.

`base01`, `base02`, `base04` and `base06` are greys between the ANSI greys;
vogix2 does not store them — they are computed levels of the grey scales at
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

## 9. From vogix16

vogix2 replaces vogix16 ([decision register](research/notes/v-decisions.md)):

| vogix16 | vogix2 |
|---|---|
| base00 background | `background` |
| base03 foreground-comment | `background-bright` |
| base05 foreground-text | `foreground` |
| base07 foreground-bright | `foreground-bright` |
| base08 success · base09 warning · base0B danger | `success` · `warning` · `danger` |
| base0C active · base0D link · base0E highlight | `active` · `link` · `highlight` |
| base01 surface · base02 selection | computed levels of `background`, typically +2 … +6 |
| base04 border | a computed level of `foreground`, typically −2 … −4 |
| base06 heading | a computed level of `foreground`, typically +4 … +5 |
| base0A notice · base0F special | removed |

Each dropped grey lands within 2.4 JND of a computed level on every theme
(`scripts/convert-vogix16.py --report`). The six role brights did not exist in
vogix16; they were derived with the rule of section 5 and committed as authored
colors.
