#!/usr/bin/env python3
"""One-shot conversion of vogix16 theme files to vogix2.

vogix16 slot -> vogix2 slot, by role (base08 is success whatever its hue):

  base00 -> background          base03 -> background-bright
  base05 -> foreground          base07 -> foreground-bright
  base0B -> danger    base08 -> success   base09 -> warning
  base0D -> link      base0E -> highlight base0C -> active

The six role brights have no vogix16 source, so they are derived once with
`vogix2.derive_bright` and then committed as authored colors. vogix16's
base01/02/04/06 stop being slots -- they become computed levels -- and base0A
(notice) / base0F (special) are removed. The report shows the level of the
background or foreground scale (-10..+10) nearest each dropped grey and how far
it is, in JND (deltaEOK / 0.02).

  python3 scripts/convert-vogix16.py            # rewrite every vogix16 theme, print report
  python3 scripts/convert-vogix16.py --report   # report only; reads the vogix16
                                                # originals from the `main` branch
"""

import subprocess
import sys

import tomllib
import vogix2 as v

FROM = {
    "background": "base00",
    "danger": "base0B",
    "success": "base08",
    "warning": "base09",
    "link": "base0D",
    "highlight": "base0E",
    "active": "base0C",
    "foreground": "base05",
    "background-bright": "base03",
    "foreground-bright": "base07",
}
DROPPED_GREYS = {
    "base01": "surface",
    "base02": "selection",
    "base04": "border",
    "base06": "heading",
}


def convert(old, polarity):
    c = {k: val.lower() for k, val in old["colors"].items()}
    new = {slot: c[src] for slot, src in FROM.items()}
    for role in v.ROLES:
        new[f"{role}-bright"] = v.derive_bright(new[role], polarity)
    return new


def header(path):
    lines = []
    for line in path.read_text().splitlines():
        if not line.startswith("#"):
            break
        lines.append(line.replace("Scheme: vogix16", "Scheme: vogix2"))
    return lines


def render(path, polarity, colors):
    out = header(path) + ["", f'polarity = "{polarity}"', "", "[colors]"]
    width = max(len(s) for s in v.SLOTS)
    for ansi, slot in enumerate(v.SLOTS):
        out.append(f'{slot:<{width}} = "{colors[slot]}"  # ANSI {ansi}')
    return "\n".join(out) + "\n"


def report(name, variant, old, new):
    c = {k: val.lower() for k, val in old["colors"].items()}
    parts = []
    for key, what in DROPPED_GREYS.items():
        target = v.hex_to_oklab(c[key])
        de, where = min(
            (v.delta_eok(v.hex_to_oklab(h), target), f"{s}{j:+d}")
            for s in ("background", "foreground")
            for j, h in zip(range(-v.STEPS, v.STEPS + 1), v.scale(new, s))
        )
        parts.append(f"{what}={where} {de / v.JND:.1f} JND")
    bg = new["background"]
    worst = min((v.contrast(new[f"{r}-bright"], bg), r) for r in v.ROLES)
    print(
        f"  {name:<14} {variant:<5} "
        + "  ".join(parts)
        + f"  | lowest bright contrast {worst[0]:.2f} ({worst[1]})"
    )


def original(path):
    """The vogix16 file: the working copy if not yet converted, else `main`'s."""
    t = v.load(path)
    if "base00" in t.get("colors", {}):
        return t
    rel = path.relative_to(v.ROOT).as_posix()
    return tomllib.loads(
        subprocess.check_output(["git", "-C", str(v.ROOT), "show", f"main:{rel}"], text=True)
    )


def main():
    write = "--report" not in sys.argv
    for d in v.theme_dirs():
        for variant, polarity in v.POLARITIES.items():
            path = d / f"{variant}.toml"
            current = v.load(path)
            old = original(path)
            if write and "base00" not in current.get("colors", {}):
                print(f"  {d.name}/{variant}.toml is already vogix2, skipped")
                continue
            new = convert(old, polarity) if write else current["colors"]
            report(d.name, variant, old, new)
            if write:
                path.write_text(render(path, polarity, new))


if __name__ == "__main__":
    main()
