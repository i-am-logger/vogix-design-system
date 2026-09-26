#!/usr/bin/env python3
"""Generate the SVG theme previews FROM the theme files (the source of truth).

assets/vogix2_<theme>.svg shows, for night (left) and day (right), the eight
vogix2 scales in ANSI order, each at N=8 levels: level 1 is the theme's normal
color (ANSI n), level 8 its bright color (ANSI n+8), levels 2-7 computed by
the reference. Run with --check to fail if any committed SVG is out of date.

  python3 scripts/generate-previews.py           # (re)write all SVGs
  python3 scripts/generate-previews.py --check   # CI: verify up to date
"""

import sys

import vogix2 as v

ASSETS = v.ROOT / "assets"
N = 8
COL_W, LABEL_W, SW, SH, GAP, ROW, TOP = 500, 150, 38, 26, 4, 36, 78
HEIGHT = TOP + ROW * len(v.SCALES) + 20


def title(theme):
    return theme.replace("_", " ").title()


def column(x0, colors, heading):
    bg, fg, fgb = colors["background"], colors["foreground"], colors["foreground-bright"]
    out = [
        f'  <rect x="{x0}" y="0" width="{COL_W}" height="{HEIGHT}" fill="{bg}"/>',
        f'  <text x="{x0 + COL_W // 2}" y="34" font-family="sans-serif" font-size="20" '
        f'font-weight="bold" text-anchor="middle" fill="{fgb}">{heading}</text>',
        f'  <text x="{x0 + LABEL_W}" y="62" font-family="monospace" font-size="11" fill="{fg}">'
        f"level 1 (normal) … level {N} (bright)</text>",
    ]
    for i, name in enumerate(v.SCALES):
        y = TOP + ROW * i
        out.append(
            f'  <text x="{x0 + 16}" y="{y + 18}" font-family="monospace" font-size="13" '
            f'fill="{fg}">{i:>2}/{i + 8:<2} {name}</text>'
        )
        for k, h in enumerate(v.scale(colors[name], colors[f"{name}-bright"], N)):
            x = x0 + LABEL_W + k * (SW + GAP)
            stroke = f' stroke="{fg}" stroke-width="1"' if k in (0, N - 1) else ""
            out.append(f'  <rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="3" fill="{h}"{stroke}/>')
    return out


def render(theme):
    d = v.ROOT / theme
    night, day = v.load(d / "night.toml")["colors"], v.load(d / "day.toml")["colors"]
    lines = [
        f"<!-- generated from {theme}/{{night,day}}.toml by scripts/generate-previews.py;"
        " edit the TOML, not this file -->",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * COL_W}" height="{HEIGHT}" '
        f'viewBox="0 0 {2 * COL_W} {HEIGHT}">',
        *column(0, night, f"{title(theme)} Night"),
        *column(COL_W, day, f"{title(theme)} Day"),
        "</svg>",
    ]
    return "\n".join(lines) + "\n"


def main():
    check = "--check" in sys.argv
    stale = []
    expected = set()
    for d in v.theme_dirs():
        path = ASSETS / f"vogix2_{d.name}.svg"
        expected.add(path.name)
        svg = render(d.name)
        if check:
            if not path.exists() or path.read_text() != svg:
                stale.append(path.name)
        else:
            path.write_text(svg)
    orphans = sorted(p.name for p in ASSETS.glob("*.svg") if p.name not in expected)
    if check:
        for name in stale:
            print(f"  FAIL assets/{name} is out of date; run scripts/generate-previews.py")
        for name in orphans:
            print(f"  FAIL assets/{name} belongs to no theme")
        if stale or orphans:
            return 1
        print(f"  ok   {len(expected)} previews up to date")
    else:
        for name in orphans:
            (ASSETS / name).unlink()
            print(f"  removed assets/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
