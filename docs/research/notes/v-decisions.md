# V — decisions

The register of the Vogix design system's decisions: what is decided, why, and what
would reverse it.

### D1. A theme is the 16 ANSI colors, named by role

vogix slot n is ANSI n; slot n+8 is its `-bright`. Names are roles —
background, danger, success, warning, link, highlight, active, foreground —
never hues. **Why:** one palette that is both an ANSI terminal palette and a
functional design system; base16 and base24 already assign ANSI numbers
(note D). **Reverses if:** a role needs its own color that no ANSI slot can
carry.

### D2. No roles outside the ANSI slots

Every role has an ANSI number. **Why:** the system is exactly ANSI-shaped, so
every theme is a complete terminal palette. **Reverses if:** a consumer shows
a real need no level of the eight scales meets.

### D3. A scale runs background (−10) → normal (0) → bright (+10)

Each of the 8 colors has 10 steps on each side by default: toward the
background (tints) and toward its bright (emphasis). Level j is |j|/10 along
the Oklab line to the matching end, gamut-mapped. **Why:** the lower half
gives tinted fills and the dark half of a blink; 10 steps per side is fine
enough for smooth one-level-per-frame animation and coarse enough to name.
**Reverses if:** apps need levels beyond bright or darker than the
background.

### D4. A theme file holds exactly the 16 colors; everything else is computed

A theme states its 16 ANSI colors. Every other color — the greys between them
(what base16 calls `base01`, `base02`, `base04`, `base06`), every tint and
every emphasis level — is computed at runtime from those 16, identically in
every consumer. **Why:** a theme is a small set of design decisions; the
system derives the rest deterministically. **Reverses if:** a computed level
has to be hand-tuned per theme.

### D5. Bright is one third of the way to the polarity's extreme

When a bright has to be derived (a base16 import), its lightness moves a third
of the remaining way to white (dark theme) or black (light theme), at the
normal's hue and chroma, then gamut-mapped (which may lower the chroma). **Why:** scale-free, never reaches the extreme, and always more
prominent against the background. **Reverses if:** derived brights
consistently need correcting in one direction.

### D6. A base16 color is placed by the palette's greys, guarded by contrast

base16 gives one color per role and does not say where on the scale it sits.
The palette places it, anywhere from 0 to +10 in tenths, by its lightness
along its eight greys `base00` → `base07`; if that would leave the normal
below 4.5:1, the level moves toward 0. **Why:** the palette's own greys are
the only lightness reference base16 provides, and the guard keeps every
normal the importer builds legible; a role whose own color is below 4.5:1
stays at 0 as given. Placement is fixed at tenths so a base16 theme imports to
one set of 16 colors whatever step count a consumer renders. **Reverses if:**
imported scales systematically look wrong against their base16 source.

### D7. The runtime lives in the Vogix app; this repo is the design system

This repo holds the spec, research, theme data, previews and a small
reference that makes every number checkable; the Vogix app implements the spec
and must reproduce `docs/conformance/vectors.json`. **Why:** the app is the only
consumer and owns loading and templates. **Reverses if:** a second consumer
wants the math as a library.

### D8. base24's `base10` and `base11` are dropped

base24 calls them "Darker Background" and "The Darkest Background", darker
than `base00`, with no ANSI number, and falls both back to `base00`;
`base00` stays `background`. **Why:** the scheme has no level darker than the
background. **Reverses if:** the scheme grows levels darker than
the background.

### D9. Animations step one level per frame

Pulse is 0 → +10 → 0 and blink is −10 → +10 → −10, one level per frame, so an
animation is the same fixed sequence of colors on every consumer; each is
defined as one seamless loop period (20 and 40 frames). **Why:** deterministic
and precomputable. **Reverses if:** an animation needs easing or a length
other than the level count.

### D10. Legibility is corrected at runtime; theme files stay as designed

Text colors have a 4.5:1 bar and `background-bright` 3:1 on the background.
A consumer that finds a shortfall — in a vogix theme or an import — never
rejects the palette: it accepts it as is with a warning, or corrects it at
runtime by moving each short color just far enough from the background
(same hue and chroma), then re-deriving any bright no longer more prominent
than its normal. **Why:** a theme file is the design as its author made it;
legibility is enforced where the colors are used. **Reverses if:** a
corrected palette looks wrong enough that authors would rather fix the file.

### D11. Indistinguishable colors are warned about, never corrected

The six roles must differ from each other and from `foreground`, and every
color from its bright, by at least two JND (deltaEOK 0.04). Closer pairs are
warned about and left as they are. **Why:** unlike a contrast shortfall,
there is no neutral fix: which color should move, and where, is the theme
author's call. **Reverses if:** a monochrome theme style needs an explicit
exemption rather than a warning.
