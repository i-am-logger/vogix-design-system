# Changelog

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
