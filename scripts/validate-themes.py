#!/usr/bin/env python3
"""Structure of every vogix theme file.

Fails (exit 1) unless each theme directory has night.toml and day.toml, and
each file:
  - parses as TOML
  - has polarity "dark" (night) or "light" (day)
  - has a [colors] table with exactly the 16 vogix slots, each "#rrggbb"

and no `.toml` sits where the Vogix app would read it as a theme: none but
night.toml and day.toml in a theme directory, none directly inside a
non-theme directory.

and the hand-written listings agree with the theme directories:
  - no top-level directory other than the non-theme ones below
  - README.md states the theme count and lists every theme in its table
  - THEMES.md shows every theme's preview

Color quality (contrast, ordering, polarity) is audit-themes.py's job.
"""

import re
import sys

import vogix as v

HEX = re.compile(r"^#[0-9a-f]{6}$")
NON_THEMES = {"assets", "docs", "scripts"}


def check(path, polarity):
    errors = []
    try:
        t = v.load(path)
    except Exception as e:  # noqa: BLE001 -- any parse failure is a finding
        return [f"not valid TOML: {e}"]
    if t.get("polarity") != polarity:
        errors.append(f'polarity is {t.get("polarity")!r}, want "{polarity}"')
    colors = t.get("colors")
    if not isinstance(colors, dict):
        return errors + ["no [colors] table"]
    missing = [s for s in v.SLOTS if s not in colors]
    extra = sorted(set(colors) - set(v.SLOTS))
    if missing:
        errors.append(f"missing {', '.join(missing)}")
    if extra:
        errors.append(f"not vogix slots: {', '.join(extra)}")
    for slot, value in colors.items():
        if not isinstance(value, str) or not HEX.match(value):
            errors.append(f"{slot} = {value!r} is not lowercase #rrggbb")
    return errors


def listings(names):
    errors = []
    dirs = {
        p.name
        for p in v.ROOT.iterdir()
        if p.is_dir() and not p.is_symlink() and not p.name.startswith(".") and p.name != "result"
    }
    for d in sorted(NON_THEMES & dirs):
        for f in sorted((v.ROOT / d).glob("*.toml")):
            errors.append(f"{d}/{f.name} would be read as a theme by the Vogix app")
    for n in names:
        for f in sorted((v.ROOT / n).glob("*.toml")):
            if f.stem not in v.POLARITIES:
                errors.append(f"{n}/{f.name} is not night.toml or day.toml")
    for d in sorted(dirs - NON_THEMES - set(names)):
        errors.append(f"top-level directory {d}/ is neither a theme nor a known non-theme directory")
    readme = (v.ROOT / "README.md").read_text()
    if f"{len(names)} themes" not in readme or f"all {len(names)} in" not in readme:
        errors.append(f"README.md does not state the theme count ({len(names)}) in both places")
    rows = [line for line in readme.splitlines() if line.startswith("| **")]
    listed = [n.strip() for line in rows for n in line.split("|")[2].split(",")]
    for n in sorted(set(names) - set(listed)):
        errors.append(f"README.md's theme table does not list {n}")
    for n in sorted(set(listed) - set(names)):
        errors.append(f"README.md's theme table lists {n}, which is not a theme")
    gallery = (v.ROOT / "THEMES.md").read_text()
    for n in names:
        if f"assets/vogix_{n}.svg" not in gallery:
            errors.append(f"THEMES.md does not show {n}")
    return errors


def main():
    dirs = v.theme_dirs()
    failed = 0
    for e in listings([d.name for d in dirs]):
        print(f"  FAIL {e}")
        failed += 1
    for d in dirs:
        for variant, polarity in v.POLARITIES.items():
            path = d / f"{variant}.toml"
            if not path.exists():
                print(f"  FAIL {d.name}: {variant}.toml is missing")
                failed += 1
                continue
            for e in check(path, polarity):
                print(f"  FAIL {d.name}/{variant}.toml: {e}")
                failed += 1
    if not dirs:
        print("  FAIL no theme directories found")
        return 1
    if failed:
        return 1
    print(f"  ok   {len(dirs)} themes, {2 * len(dirs)} variants, 16 slots each")
    return 0


if __name__ == "__main__":
    sys.exit(main())
