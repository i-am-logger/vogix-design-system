# Scripts

Python standard library only; run them from the repository root or through
`devenv` (see `devenv.nix` for the tasks that run them).

| script | does |
|---|---|
| `vogix2.py` | **The reference implementation**: sRGB ⇄ Oklab ⇄ OkLCh, CSS Color 4 gamut mapping, WCAG contrast, scales, bright derivation, base16/base24/ansi16 import. Every number in the docs comes from here. |
| `test_vogix2.py` | The reference's properties: Ottosson's reference values, exact hex round-trip, scale endpoints and monotonic lightness, import placement. |
| `validate-themes.py` | Structure: both variants, polarity, exactly the 16 slots, lowercase hex. |
| `audit-themes.py` | Quality: grey ordering, WCAG AA 4.5:1 for every slot on the background, bright more prominent than normal. |
| `generate-previews.py` | Renders `assets/vogix2_<theme>.svg`; `--check` fails if stale. |
| `generate-examples.py` | Renders `docs/examples.md` and `docs/conformance/vectors.json`; `--check` fails if stale. |
| `check-sources.sh` | The source-provenance gate over `docs/research/sources/MANIFEST.toml`. |
| `convert-vogix16.py` | The one-shot vogix16 → vogix2 conversion (kept for the record; `--report` shows where dropped greys land). |
