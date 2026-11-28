# V — decisions

The register of the Vogix design system's decisions: what is decided, why, and
what would reverse it.

### D1. A theme is the 16 ANSI colors, named by role

Slot n is ANSI n; slot n + 8 is its `-bright`. Names are roles —
background, danger, success, warning, link, highlight, active, foreground —
never hues. **Why:** one palette that is both an ANSI terminal palette and a
functional design system; base16 and base24 already assign ANSI numbers
(note D). **Reverses if:** a role needs its own color that no ANSI slot can
carry.

### D2. No roles outside the ANSI slots

Every role has an ANSI number. **Why:** the system is exactly ANSI-shaped, so
every theme is a complete terminal palette. **Reverses if:** a consumer shows
a need that no level of the eight scales meets.

### D3. A scale runs background (−s) → color (0) → bright (+s)

Each of the 8 colors has *s* steps on each side, 10 by default: toward the
background (tints) and toward its bright (emphasis). Level j is |j|/*s* along
the Oklab line to the matching end, gamut-mapped. The background scale has no
color below `background`, so below 0 it runs half way toward black (dark) or
white (light), from the declared polarity: sunken surfaces. **Why:** the lower
half gives tinted fills and the dark half of a blink; `background[+j]` at
j/*s* keeps the levels consumers use for surfaces where the pre-v1 greys were
(DSY1), and the sunken half keeps the background row's levels distinct; 10 steps per side is fine
enough for smooth one-level-per-frame animation and coarse enough to name.
**Reverses if:** applications need levels beyond the bright or beyond the
background.

### D4. A theme file holds exactly the 16 colors; everything else is computed

A theme states its 16 ANSI colors. Every other color — every tint and every
emphasis level — is computed at runtime from those 16, identically in every
consumer. **Why:** a theme is a small set of design decisions; the system
derives the rest deterministically. **Reverses if:** a computed level has to
be tuned by hand per theme.

### D5. Bright is one third of the way to the palette's extreme

When a bright has to be computed (a base16 import or a correction), its
lightness moves a third of the remaining way to white (dark palette) or black
(light palette), at the normal's hue and chroma, then gamut-mapped, which may
lower the chroma. **Why:** it is independent of any theme's own spacing, never
reaches the extreme, and is always more prominent against the background.
**Reverses if:** computed brights consistently need correcting in one
direction.

### D6. A base16 color is placed by the palette's grey span, guarded by contrast

base16 gives one color per functional role and does not say where on the
scale it sits. The palette places it from 0 to +10 in tenths, by its lightness
along the span from `base00` to `base07`; while the built normal would be
below 4.5:1, the level moves toward 0. **Why:** the palette's grey span is the
only lightness reference base16 provides, and the guard keeps every normal the
importer builds legible; a role whose own color is below 4.5:1 stays at 0 as
given. Placement is fixed at tenths, so a base16 theme imports to one palette
whatever step count a consumer renders. **Reverses if:** imported scales
consistently look wrong against their base16 source.

### D7. The runtime lives in the Vogix app; this repository is the design system

This repository holds the specification, research, theme data, previews and a
reference implementation that makes every number checkable; the Vogix app
implements the specification and must reproduce
`docs/conformance/vectors.json`. **Why:** the app is the only consumer and
owns loading and templates. **Reverses if:** a second consumer needs the
computation as a library.

### D8. base24's `base10` and `base11` are dropped

base24 calls them "Darker Background" and "The Darkest Background" — darker
than `base00` on dark themes and lighter on light ones — gives them no ANSI
number, and falls both back to `base00`; `base00` stays `background`.
**Why:** the scheme has no level beyond the background. **Reverses if:** the
scheme adds levels beyond the background.

### D9. Animations step one level per frame

Pulse is levels 0, +1 … +*s* … +1 and blink is −*s* … +*s* … −*s* + 1, one
level per frame: one seamless loop period each (20 and 40 frames at
*s* = 10). **Why:** an animation is the same fixed sequence of colors on
every consumer, and can be precomputed. **Reverses if:** an animation needs
easing, or a period other than 2*s* or 4*s* frames.

### D10. Consumers correct legibility at runtime; this repository's themes need none

Text colors have a 4.5:1 bar and `background-bright` a 3:1 bar on the
background. A consumer that finds a shortfall — in any vogix theme or an
import — never rejects the palette: it accepts it as is with a warning, or
corrects it at runtime by moving each short color just far enough from the
background (same hue and chroma), then re-deriving any bright no longer more
prominent than its normal. A consumer never rewrites a theme file. This
repository's own themes meet every bar as authored, and the audit fails if one
does not. **Why:** a theme file is the design as its author made it, so
legibility is enforced where the colors are used; the reference themes show
the bars met by design. **Reverses if:** a corrected palette looks wrong
enough that authors would rather change the file.

### D11. Indistinguishable colors are warned about, never corrected

The six functional roles must differ from each other and from `foreground`,
and each color other than `background` from its bright, by at least two JND
(deltaEOK 0.04). A consumer warns about closer pairs and leaves them as they
are. This repository's own themes keep every pair at least two JND apart,
monochrome themes included, separated in lightness where they share a hue.
**Why:** unlike a contrast shortfall, there is no neutral correction: which
color should move, and where, is a decision for the theme author.
**Reverses if:** a monochrome theme style needs an explicit exemption.

### D12. One definition of dark and light

A palette is dark when `background` is darker than `foreground` in Oklab
lightness, otherwise light; the bright rule, correction and base16 import all
use it, and a theme's declared `polarity` must agree. **Why:** a single rule
cannot disagree with itself on a mid-grey background. **Reverses if:** a
palette with a mid-tone background needs a declared direction that differs
from its colors.

### D13. Levels are named `color[level]`

A level is written as the color's slot name with the signed level in
brackets: `danger[-8]`, `danger[0]`, `danger[+3]`. **Why:** a hyphen alone
would collide with `-bright` (`danger-8` against `danger-bright`), the
brackets read as an index into the scale, and the explicit sign keeps tints
and emphasis visibly apart. **Reverses if:** a consumer's configuration
format cannot express brackets in a key.
