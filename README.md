# vogix2 Themes

Color themes and the design system for [Vogix](https://github.com/i-am-logger/vogix).

<img src="assets/vogix2_yoga.svg" width="100%" alt="The default yoga theme: eight scales, night and day">

> The default **yoga** theme. Each row is a scale from −10 (the background)
> through 0 (the theme's normal color, ANSI n) to +10 (its bright, ANSI n+8);
> the levels between are computed. Browse all 25 in the [theme gallery](THEMES.md).

## The idea

A vogix2 theme is **16 colors, one per ANSI slot, named by role** —
`background`, `danger`, `success`, `warning`, `link`, `highlight`, `active`,
`foreground`, and each one's `-bright`. So every theme is a working ANSI
terminal palette *and* a functional design system: colors mean something
(danger, success, the active item), and the hue that fills a role is the
theme's choice.

Each pair becomes a scale of computed levels, −10 … +10 by default: tints
from the background up to the normal color, emphasis from normal to bright —
in Oklab, so the steps look even and the role keeps its hue. Pulse and blink
animations step through the same levels.
base16, base24 and ANSI themes import onto the same 16 slots. A theme file
holds 16 colors; at runtime it offers 168: each of the 8 colors with its 20
levels.

- **[Design system](docs/design-system.md)** — the spec: slots, file format,
  scales, legibility, importing.
- **[Worked examples](docs/examples.md)** — every rule applied, with numbers.
- **[Research](docs/research/)** — pinned primary sources, notes, and the
  decision register.
- **[Conformance vectors](docs/conformance/vectors.json)** — what an
  implementation must reproduce.

## Repository structure

```
{theme}/              day.toml (light) and night.toml (dark)
assets/               generated SVG previews
docs/
  design-system.md    the spec
  examples.md         generated worked examples
  conformance/        generated conformance vectors
  research/           sources (sha256-pinned) and notes
scripts/              the reference implementation and checks
```

## Theme format

```toml
# Yoga theme - night variant
# Scheme: vogix2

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
background-bright = "#51463e"  # ANSI 8
danger-bright     = "#ff9085"  # ANSI 9
success-bright    = "#88dd87"  # ANSI 10
warning-bright    = "#ffbc59"  # ANSI 11
link-bright       = "#89c0ff"  # ANSI 12
highlight-bright  = "#e7a7ff"  # ANSI 13
active-bright     = "#78e0f1"  # ANSI 14
foreground-bright = "#f7f4ee"  # ANSI 15
```

## Available themes

25 themes, each with a night (dark) and a day (light) variant:

| Category | Themes |
|----------|--------|
| **Natural** | aikido, arctic_aurora, crystal_cave, desert, forest_night, green, nordic, ocean_depths, sepia, volcanic, walnut, yoga |
| **Hacker** | amber, cyber, cyberspace, ghost, mainframe, matrix, military, white |
| **Modern** | blue, futuristic, purple |
| **Vintage** | orange, retro |

**[Theme gallery with previews →](THEMES.md)**

## Development

The environment is [devenv](https://devenv.sh); `devenv test` runs exactly
what CI runs:

| task | checks |
|---|---|
| `test:fmt` | treefmt (ruff, nixpkgs-fmt, shfmt, shellcheck) |
| `test:sources` | every cited source is pinned and hashes right |
| `test:reference` | the reference implementation's own properties |
| `test:themes` | structure and quality of every theme |
| `test:previews` | the SVG previews match the theme files |
| `test:examples` | the worked examples and vectors match the reference |

See [scripts/README.md](scripts/README.md) for the scripts.

### Creating a theme

1. Create `{name}/night.toml` and `{name}/day.toml` with all 16 slots.
2. Choose hues per role; keep structure in the background and foreground scales.
3. `devenv shell -- dev-previews`, then `devenv test`.
4. Add the theme to [THEMES.md](THEMES.md).

## License

[CC BY-NC-SA 4.0](LICENSE) - Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International
