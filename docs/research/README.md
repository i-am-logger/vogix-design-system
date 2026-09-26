# Research

The evidence the vogix2 design system rests on.

- [`sources/MANIFEST.toml`](sources/MANIFEST.toml) — every primary source, pinned
  by sha256. `retrieved` sources are committed in `sources/`; `external` ones
  were read and hash-verified but are not redistributable.
- [`notes/`](notes/) — one note per group, each answering one question and
  citing the sources it rests on with `[[source: <key>]]`.

`scripts/check-sources.sh` (the `test:sources` task) fails when a pinned file
is missing or re-hashed, a file has no manifest entry, or any Markdown or
Python file cites a key the manifest lacks or marks `gated`.

| note | question |
|---|---|
| [A — color spaces](notes/a-color-spaces.md) | Which space do scales interpolate in, and why Oklab? |
| [B — contrast](notes/b-contrast.md) | How is legibility measured? |
| [C — gamut mapping](notes/c-gamut-mapping.md) | What happens when a computed level is not a displayable sRGB color? |
| [D — scheme shapes](notes/d-scheme-shapes.md) | How do ANSI, base16 and base24 map onto vogix2? |
| [E — dynamic color](notes/e-dynamic-color.md) | What vogix2 takes from Material's dynamic color, and what it does not |
| [V — decisions](notes/v-decisions.md) | The register of design decisions and what would reverse each |
