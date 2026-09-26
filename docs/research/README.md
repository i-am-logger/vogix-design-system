# Research

The evidence the Vogix design system rests on.

- [`sources/MANIFEST.toml`](sources/MANIFEST.toml) — every primary source,
  pinned by sha256. `retrieved` sources are committed in `sources/`;
  `external` sources were read and hash-verified but are not redistributed.
- [`notes/`](notes/) — one note per question (A–E), each citing the sources it
  rests on with `[[source: <key>]]`, and the decision register (V).

`scripts/check-sources.sh` (the `test:sources` task) fails when a pinned file
is missing or does not match its hash, a file has no manifest entry, a
citation is malformed, or any file in the repository cites a key the manifest
lacks or marks `gated`.

| note | question |
|---|---|
| [A — color spaces](notes/a-color-spaces.md) | Which space do scales interpolate in, and why Oklab? |
| [B — contrast](notes/b-contrast.md) | How is legibility measured? |
| [C — gamut mapping](notes/c-gamut-mapping.md) | What happens when a computed level is not a displayable sRGB color? |
| [D — scheme shapes](notes/d-scheme-shapes.md) | How do ANSI, base16 and base24 map onto vogix? |
| [E — dynamic color](notes/e-dynamic-color.md) | What does vogix take from Material's dynamic color, and what not? |
| [V — decisions](notes/v-decisions.md) | The register of design decisions and what would reverse each |

## Licensing of the sources

The files in `sources/` are copies of third-party documents, kept to verify
the citations. They remain under their own terms — W3C documents under the
W3C Document License, ECMA-48 under Ecma International's terms, the Material
Color Utilities files under Apache-2.0 (their headers state it), the
tinted-theming files under their repositories' licenses, and Björn Ottosson's
articles under his copyright — and are not covered by this repository's
LICENSE.
