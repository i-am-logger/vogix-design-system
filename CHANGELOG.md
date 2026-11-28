# Changelog

## 1.0.0-unstable.6 (2026-11-28)

- **Domain themes select like the website:** the website marks every focus
  and selection with its accent and lights things with its glow, so in
  `land`, `sea`, `air`, `space` and `cyber` `active` is now the website's
  accent and `highlight` its lit color, by night and by day. `link` keeps the
  accent's hue, moved only far enough to stay two JND from `active`. Before,
  `active` and `highlight` were derived teal and pink that the website never
  shows.

## 1.0.0-unstable.5 (2026-11-28)

- **Domain themes match the Aether Defense Systems website:** `land`, `sea`,
  `air`, `space` and `cyber` take the website's domain modes (its
  `src/themes.css`): `background` is its ground, `foreground` its text and
  `link` its link color, by night and by day, and by night `link-bright` is its
  lit link. The rest follows the design system: `foreground-bright` and the
  day `link-bright` by the bright rules, `background-bright` from the
  website's ground mid tone at 3.4:1, and the other five roles semantic,
  muted toward the ground. The 1.0.0-unstable.4 domain colors were a separate
  proposal and did not match the website.

## 1.0.0-unstable.4 (2026-11-28)

- **base16 placement on light palettes:** the normal is found by a bisection
  on its lightness (64 halvings), which converges; the earlier fixed-point
  iteration oscillated near the bright end and its answer depended on the
  iteration count.

- **Themes:** five domain themes, `land`, `sea`, `air`, `space` and `cyber`:
  one hue per domain in the background and foreground scales, the six roles
  semantic and muted toward it. The earlier `cyber` theme is renamed `neon`,
  same colors. space/day's background is `#f2f0fa` so its surface levels stay
  distinct.
- **Warning and danger:** in every theme they are at least 15° of hue apart
  and two JND apart (a test).

- **Light palettes' brights:** more prominent through chroma, not darkness.
  A day bright is now 0.020 … 0.050 darker than its normal with more chroma,
  where it was a third of the way to black, which turned warm brights dark
  brown (amber/day highlight-bright was `#250700`). Every day theme's brights
  are rebuilt by the rule; dark palettes are unchanged.
- **Warm floor:** no warm functional color in a day theme is below Oklab
  lightness 0.40. amber/day warning `#7b4400` → `#7e4112`, link `#664400` →
  `#655401`, highlight `#592d00` → `#8d2f13`; mainframe/day warning `#753b00`
  → `#794022` (kept 15° toward yellow from danger). Each keeps 4.5:1 and two JND from the other roles.

- **Background scale (changes values from 1.0.0-unstable.3, same names):**
  `background[0]` is `background` again and `background[+j]` is j/10 of the
  way to `background-bright`, as on every scale, so the levels consumers use
  for surfaces sit where the pre-v1 surface greys did (`background[+2]` is
  near vogix16's `base01`). In unstable.3, `background[+1]` was 55 % of the
  way, a lightness jump of 0.11–0.14 that turned warm themes' panels brown.
  Below 0 the scale runs toward black (dark) or white (light) from the
  declared `polarity`, half way at −10: sunken surfaces. Consumers pass the
  polarity for levels below 0.

## 1.0.0-unstable.3 (2026-11-27)

- **Background scale:** its levels run evenly from `background` (−10) to
  `background-bright` (+10). Before, its levels −10 … 0 were all `background`,
  so half the row was one color; now every level is a distinct color in every
  theme. Its level 0 is the midpoint; `background[-10]` is `background`.

## 1.0.0-unstable.2 (2026-11-27)

- **Themes:** every theme now meets every bar as authored. `background-bright`
  reaches 3:1 on `background` in the 45 files where it fell short, and colors
  that must be told apart are at least two JND apart in the 16 files where they
  were closer; only lightness changed, so each theme keeps its hues.
- **Audit:** `scripts/audit-themes.py` fails on these instead of warning.

## 1.0.0-unstable.1 (2026-11-27)

The first release of the Vogix design system.

- **Scheme:** a theme is 16 colors, one per ANSI slot, named by role.
- **Scales:** each of the 8 colors has levels −10…+10 through `background`,
  the color and its bright, computed in Oklab and named like `danger[-8]`.
- **Legibility:** contrast bars on `background` (4.5:1 text, 3:1
  `background-bright`); a consumer accepts with warnings or corrects at
  runtime, and warns about colors closer than two JND.
- **Motion:** pulse and blink step one level per frame.
- **Imports:** ansi16 and base24 map directly; base16 places each role's color
  on its scale.
- **Conformance:** exact computation steps and vectors an implementation must
  reproduce; a reference implementation generates every number.
- **Themes:** 25 themes, night and day.
