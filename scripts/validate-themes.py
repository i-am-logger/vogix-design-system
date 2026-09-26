#!/usr/bin/env python3
"""Structure of every vogix2 theme file.

Fails (exit 1) unless each theme directory has night.toml and day.toml, and
each file:
  - parses as TOML
  - has polarity "dark" (night) or "light" (day)
  - has a [colors] table with exactly the 16 vogix2 slots, each "#rrggbb"

Colour quality (contrast, ordering) is audit-themes.py's job.
"""

import re
import sys

import vogix2 as v

HEX = re.compile(r"^#[0-9a-f]{6}$")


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
        errors.append(f"not vogix2 slots: {', '.join(extra)}")
    for slot, value in colors.items():
        if not isinstance(value, str) or not HEX.match(value):
            errors.append(f"{slot} = {value!r} is not lowercase #rrggbb")
    return errors


def main():
    dirs = v.theme_dirs()
    failed = 0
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
