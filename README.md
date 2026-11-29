# Vogix Design System

The design system of [Vogix](https://github.com/i-am-logger/vogix): the
specification, its research and decision register, a reference
implementation, conformance vectors, and the themes of the `vogix` color
scheme.

<img src="assets/vogix_yoga.svg" width="100%" alt="The default yoga theme: eight scales from −10 to +10, night and day">

> The default **yoga** theme. Each row is a scale from −10 (the background)
> through 0 (the theme's color, ANSI n) to +10 (its bright, ANSI n + 8); the
> levels between are computed. Browse all 31 in the [theme gallery](THEMES.md).

## Overview

A vogix theme is **16 colors, one per ANSI slot, named by role**:
`background`, `danger`, `success`, `warning`, `link`, `highlight`, `active`,
`foreground`, and each one's `-bright`. Every theme is therefore a complete
ANSI terminal palette and a functional palette: colors carry meaning (danger,
success, the active item), and the hue that fills a role is the theme's
choice.

Each color becomes a scale through `background`, the color and its bright:
levels −10 … +10 by default, tints below the color and emphasis above it,
computed in Oklab so the steps look even and the role keeps its hue. Pulse
and blink animations step through the same levels. A theme file holds 16
colors; a consumer derives 168 from them. base16, base24 and ANSI 16 themes
import onto the same 16 slots.

- **[Specification](docs/design-system.md)** — principles, slots, theme files,
  scales, the bright rule, legibility, motion, importing, conformance.
- **[Worked examples](docs/examples.md)** — every rule applied, with numbers.
- **[Research](docs/research/)** — pinned primary sources, notes and the
  decision register.
- **[Conformance vectors](docs/conformance/vectors.json)** — what an
  implementation must reproduce.

## Repository structure

```
{theme}/              day.toml (light) and night.toml (dark)
assets/               generated SVG previews
docs/
  design-system.md    the specification
  examples.md         generated worked examples
  conformance/        generated conformance vectors
  research/           sources (sha256-pinned), notes, decision register
scripts/              the reference implementation and checks
```

## Themes

31 themes, each with a night (dark) and a day (light) variant:

| Category | Themes |
|----------|--------|
| **Natural** | aikido, arctic_aurora, crystal_cave, desert, forest_night, green, nordic, ocean_depths, sepia, volcanic, walnut, yoga |
| **Hacker** | amber, cyberspace, ghost, mainframe, matrix, military, neon, white |
| **Modern** | blue, futuristic, purple |
| **Vintage** | orange, retro |
| **Domain** | air, aware, cyber, land, sea, space |

**[Theme gallery with previews →](THEMES.md)**

## Development

The environment is [devenv](https://devenv.sh); `devenv test` runs every
check, and the pre-push hook runs it:

| task | checks |
|---|---|
| `test:fmt` | treefmt (ruff, nixpkgs-fmt, deadnix, statix, shfmt, shellcheck) |
| `test:sources` | every cited source is pinned and matches its hash |
| `test:reference` | the reference implementation's unit tests |
| `test:themes` | structure, listings and quality of every theme |
| `test:previews` | the SVG previews match the theme files |
| `test:examples` | the worked examples and vectors match the reference |

See [scripts/README.md](scripts/README.md) for the scripts.

### Releasing

There is no release bot and no GitHub Actions. Set `VERSION` in
`scripts/vogix.py`, the spec's version line and the version's entry in
[CHANGELOG.md](CHANGELOG.md) (the tests check they agree), merge to `main`,
then tag `main` here and push:

```sh
git tag -a v1.0.0-unstable.1 -m "v1.0.0-unstable.1"
git push origin main v1.0.0-unstable.1
```

### Creating a theme

1. Create `{name}/night.toml` and `{name}/day.toml` with all 16 slots and the
   matching `polarity`.
2. Choose a hue per role; keep structure in the background and foreground
   scales.
3. Add the theme to the table above (and update the theme count) and to
   [THEMES.md](THEMES.md).
4. Run `devenv shell -- dev-previews`, then `devenv test`.

## License

The specification, themes and scripts are licensed under
[CC BY-NC-SA 4.0](LICENSE). The third-party documents in
`docs/research/sources/` remain under their own terms
([research/README.md](docs/research/README.md#licensing-of-the-sources)).
