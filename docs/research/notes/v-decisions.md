# V — decisions

The register of vogix2's design decisions: what was decided, why, and what
would reverse it.

### D1. A theme is the 16 ANSI colors, named by role

vogix2 slot n is ANSI n; slot n+8 is its `-bright`. Names are roles —
background, danger, success, warning, link, highlight, active, foreground —
never hues. **Why:** one palette that is both an ANSI terminal palette and a
functional design system; base16 and base24 already assign ANSI numbers
(note D). **Reverses if:** a role needs its own color that no ANSI slot can
carry.

### D2. `notice` and `special` are removed

vogix16 invented them to fill base16's `base0A` and `base0F`; neither has an
ANSI number, and vogix used them in four places. **Why:** the system is
exactly ANSI-shaped. **Reverses if:** a consumer shows a real need no level of
the eight scales meets.

### D3. A scale runs background (−10) → normal (0) → bright (+10)

Each ANSI pair's scale has 10 steps on each side of its normal color by
default: toward the background (tints) and toward the bright (emphasis). Level
j is j/10 along the Oklab line to the matching end, gamut-mapped. **Why:**
the owner's call — the lower half gives tinted fills and the dark half of a
blink; 10 per side is enough to name every visibly different tint below and
steps finer than one JND above, and matches animation frames. **Superseded:**
the first version ran normal (1) → bright (N) only. **Reverses if:** apps
need levels beyond bright or darker than the background.

### D4. All 16 colors are required in a theme file

**Why:** a design system states its colors. Deriving missing ends is an
importer's job (base16), not a theme's. **Reverses if:** hand-authoring brights
proves to be pure busywork across themes.

### D5. Bright is one third of the way to the polarity's extreme — *accepted*

When an end must be derived, lightness moves a third of the remaining way to
white (dark) or black (light), keeping hue and chroma. **Why:** a first rule
using the theme's foreground → foreground-bright step pushed most dark-theme
brights to pure white; a fraction of the remaining headroom is scale-free and
never reaches the extreme. The owner reviewed the 150 derived brights and
accepted them. **Reverses if:** future brights consistently need hand
correction in one direction.

### D6. A base16 color is placed by the palette's greys, guarded by contrast — *resolved*

base16 gives one color per role and does not say where on the scale it sits.
**The owner's call:** the palette places it, anywhere from 0 to +10, measured
by its lightness along the palette's eight greys `base00` → `base07`; if that
would leave the normal below 4.5:1, the level moves toward 0. Over the 303
base16 themes vogix vendors, the 1818 role colors land at every level (719 at
0, the rest spread 1 … 10), and every normal the importer builds passes 4.5:1;
the 625 that do not are level 0, the theme's own color, already below 4.5:1.
**Superseded:** a ruler along `base05` → `base07` only, which put almost every
color at the normal end.

### D7. The runtime lives in vogix; this repo is the design system

This repo holds the spec, research, theme data, previews and a small
reference that makes every number checkable; vogix implements the spec and
must reproduce `docs/conformance/vectors.json`. **Why:** vogix is the only
consumer and already owns loading and templates; one pin instead of two.
**Reverses if:** a second consumer wants the math as a library.

### D8. Dropped vogix16 greys become computed levels — *resolved*

With scales running from the background (−10) through each color, every
vogix16 in-between grey lands on a computed level: surface and selection on
`background` (+2 … +6), border on `foreground`'s lower half (−2 … −4), heading
on `foreground` (+4 … +5), each within 2.4 JND on all 50 variants
(`scripts/convert-vogix16.py --report`). The first scale model (normal →
bright only) left border about five JND from any level; D3's revision closed
that gap.

### D9. base24's `base10` and `base11` are dropped

base24 calls them "Darker Background" and "The Darkest Background", darker
than `base00`, with no ANSI number, and falls both back to `base00`. **The
owner's call:** drop them on import; `base00` stays `background`. **Reverses
if:** vogix2 grows levels beyond `background`, away from `background-bright`
(darker surfaces than the main background).

### D10. Theme files hold 16 colors; in-between greys are computed

**The owner's call:** a theme file holds exactly the 16 ANSI slots. base16's
`base01`, `base02`, `base04`, `base06` (and vogix16's surface, selection,
border, heading) are levels of the grey scales computed at runtime, not stored.
**The owner's call on layout:** each of the 8 colors has one scale, −10 …
+10, with its bright (ANSI n+8) at +10 — D3 — for the two greys as for the
six roles. So
`base01`/`base02` are levels of background → background-bright and `base06`
a level of foreground → foreground-bright; `base04` is a level of the
foreground scale's lower half (D3, D8).

### D11. Animations step one level per frame

**The owner's call:** pulse is 0 → +10 → 0 and blink is −10 → +10 → −10, one
level per frame, so an animation is the same fixed sequence of colors on
every consumer. **Why:** deterministic and precomputable; a free-running `t`
would differ with frame timing.
