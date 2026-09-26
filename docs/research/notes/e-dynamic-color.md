# E — dynamic color (Material)

> **Group:** E · **Sources:** `[[source: material-readme]]`, `[[source: material-color-spaces]]`, `[[source: material-hct]]`, `[[source: material-tonal-palette]]`, `[[source: material-contrast]]` · **Status:** settled

## Why this note exists

vogix2's computed scales follow the idea of Android's dynamic color: a
palette computed deterministically from a few inputs, where every role is a
tone of a tonal palette. This note records what vogix2 takes from it and where
it differs.

## What Material does

- **HCT**: hue and chroma from CAM16, tone from L*; "MCU does most of
  calculation in HCT then converts the colors to sRGB for consumption"
  (`[[source: material-color-spaces]]`, Overview). Out of gamut, "HCT keeps the
  tone, and reduces chroma" (same file).
- **Tonal palette**: one hue and chroma, any tone 0–100 — "Tones matching that
  color's hue and chroma" (`[[source: material-tonal-palette]]`, `fromInt`).
- **Contrast from tone**: tone is linearised Y, so a tone difference fixes a
  contrast ratio (`[[source: material-contrast]]`, class comment).

## What vogix2 takes

1. **Computed levels, deterministic.** A scale is a function of three stored
   colors (background, the color, its bright) and the step count; any
   consumer computes the same levels.
2. **Hold lightness, reduce chroma** when out of gamut (note C).
3. **Hue and chroma are the role's identity**; lightness is what varies.

## Where vogix2 differs

| Material | vogix2 | why |
|---|---|---|
| A palette spans tone 0–100 | A scale spans the theme's background → normal → bright (−10 … +10) | A vogix2 theme is an ANSI palette; its 16 colors are design decisions, not a seed's extremes. |
| Roles pick fixed tones (primary = T40 …) | Roles are the ANSI slots; levels are sampled between them and the background | ANSI compatibility is the shape of the system. |
| Seed color → whole scheme | 16 stored colors → 8 scales, each color with 20 levels around it | vogix themes are editorial: the hue filling a role is the theme's cultural choice. |
| HCT (CAM16) | Oklab | Note A: far simpler for every consumer to implement, for interpolating between already-chosen colors. |
