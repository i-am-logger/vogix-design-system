# D — scheme shapes: ANSI, base16, base24

> **Group:** D · **Sources:** `[[source: ecma-48]]`, `[[source: base16-styling]]`, `[[source: base24-styling]]`, `[[source: tinted-shell-base16]]`, `[[source: tinted-shell-base24]]` · **Status:** settled

## Why this note exists

vogix's slots are the 16 ANSI colors, renamed by role. To import every
existing base16, base24 and ANSI theme, each foreign slot needs an ANSI
number. This note records where those numbers come from.

## ANSI

ECMA-48 defines SGR 30–37 / 40–47 as the eight colors — black, red, green,
yellow, blue, magenta, cyan, white — in that order (`[[source: ecma-48]]`,
section 8.3.117, SGR). The "bright" eight (ANSI 8–15) are the xterm/aixterm
extension every terminal ships. vogix names ANSI n by role and ANSI n+8 as
its `-bright`:

| ANSI | ECMA-48 name | vogix |
|---|---|---|
| 0 / 8 | black | background / background-bright |
| 1 / 9 | red | danger / danger-bright |
| 2 / 10 | green | success / success-bright |
| 3 / 11 | yellow | warning / warning-bright |
| 4 / 12 | blue | link / link-bright |
| 5 / 13 | magenta | highlight / highlight-bright |
| 6 / 14 | cyan | active / active-bright |
| 7 / 15 | white | foreground / foreground-bright |

The hue → role step (red → danger, …) is the conventional one; it applies only
when importing a hue-named scheme. A vogix theme states roles, and may fill
danger with any hue (aikido's danger is green).

## base16

base16's own styling guide carries an "ANSI" column
(`[[source: base16-styling]]`, the slot table): `base00` 0, `base03` 8,
`base05` 7, `base07` 15, `base08` "1 and 9", `base0A` "3 and 11", `base0B`
"2 and 10", `base0C` "6 and 14", `base0D` "4 and 12", `base0E` "5 and 13";
`base01`, `base02`, `base04`, `base06`, `base09`, `base0F` sit outside the 16
(18–21, 16, 17). tinted-shell's template assigns the palette exactly so, with
ANSI 9–14 *copies* of 1–6 (`[[source: tinted-shell-base16]]`, lines 17–22).

So base16 gives each role **one** color, and nothing says whether it is the
role's normal, its bright, or neither. vogix's import ([spec section 8](../../design-system.md#8-importing-other-schemes))
places it from the whole palette: its lightness measured along the palette's
greys `base00` → `base07` gives its level, 0 to +10; both ends are built
through it, guarded so the normal stays at 4.5:1.

## base24

base24 adds `base10`/`base11` (darker backgrounds) and `base12`–`base17`, the
bright red, yellow, green, cyan, blue and magenta (`[[source: base24-styling]]`,
the table mapping each to its base16 counterpart). tinted-shell assigns them to
ANSI 9–14 (`[[source: tinted-shell-base24]]`, lines 17–22). So base24 gives
both ends of every scale and nothing is derived. `base10`/`base11` —
"Darker Background" and "The Darkest Background", "darker than `base00`" on a
dark theme, with no ANSI number and a fallback to `base00`
(`[[source: base24-styling]]`) — are dropped: `base00` stays the background,
as tinted-shell's ANSI 0 (`[[source: tinted-shell-base24]]`). They have no
vogix slot.

## What does not map

| slot | base16 meaning | why no vogix slot |
|---|---|---|
| `base01`, `base02` | lighter background, selection | greys between the ANSI greys |
| `base04`, `base06` | dark / light foreground | greys between the ANSI greys |
| `base09` | orange | outside ANSI 0–15 (16) |
| `base0F` | dark red or brown (editor use: deprecated code, embedded-language tags) | outside ANSI 0–15 (17) |
| `base10`, `base11` | darker backgrounds (base24) | no ANSI number |
