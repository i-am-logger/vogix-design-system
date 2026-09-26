# Scripts

Python standard library only. Run them from the repository root, or through
the `devenv` tasks that run them (see `devenv.nix`).

| script | does |
|---|---|
| `vogix.py` | **The reference implementation**: sRGB ⇄ Oklab ⇄ OkLCh, CSS Color 4 gamut mapping, WCAG contrast, scales, motion, the bright rule, runtime correction, the distinguishability check, and base16/base24/ansi16 import. The worked examples and conformance vectors are generated from it. |
| `test_vogix.py` | Unit tests of the reference: Ottosson's reference values, exact hex round-trips, scale endpoints and lightness order, correction, import placement and guard. |
| `validate-themes.py` | Structure: both variants, polarity, exactly the 16 slots, lowercase hex, no stray `.toml`; the README and THEMES.md listings match the theme directories. |
| `audit-themes.py` | Quality: grey ordering, 4.5:1 on the background for every text color, bright more prominent than normal, declared polarity matches the colors; warns on `background-bright` below 3:1 and on pairs closer than two JND (`--verbose` lists them). |
| `generate-previews.py` | Renders `assets/vogix_<theme>.svg`; `--check` fails if any is stale. |
| `generate-examples.py` | Renders `docs/examples.md` and `docs/conformance/vectors.json`; `--check` fails if either is stale. |
| `check-sources.sh` | The source gate over `docs/research/sources/MANIFEST.toml`. |
