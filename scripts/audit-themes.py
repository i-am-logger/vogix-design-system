#!/usr/bin/env python3
"""The objective quality bars of every vogix theme.

Fails (exit 1) if any variant violates:
  - the greys are ordered: background -> background-bright -> foreground ->
    foreground-bright, strictly away from the background in Oklab lightness
  - foreground and foreground-bright on background meet WCAG AA text, 4.5:1
  - every role, normal and bright, on background meets 4.5:1
  - every bright is more prominent than its normal: further from the
    background in Oklab lightness, and higher WCAG contrast against it
  - the file's declared polarity matches its colors (dark: the background is
    darker than the foreground)

Warns (exit 0), never rewriting a theme file:
  - every `background-bright` below 3:1, with the color a consumer uses in
    correct mode (`vogix.correct_palette`);
  - every pair that should be distinguishable but is closer than two JND
    (`vogix.too_close`): roles from each other and from `foreground`, and a
    color from its bright.

Hue choice (success green or red, …) is the theme's choice and is not checked.
Sources: `[[source: wcag21]]` (contrast), `[[source: ottosson-oklab]]` (lightness).
"""

import sys

import vogix as v

AA_TEXT = v.AA_TEXT


def audit(colors, polarity=None):
    errors = []
    if polarity is not None and v.polarity_of(colors["background"], colors["foreground"]) != polarity:
        errors.append(f'declared polarity "{polarity}" does not match the colors')
    bg = colors["background"]
    L = {s: v.hex_to_oklab(colors[s])[0] for s in v.SLOTS}
    away = 1 if L["foreground"] > L["background"] else -1

    greys = ["background", "background-bright", "foreground", "foreground-bright"]
    for a, b in zip(greys, greys[1:]):
        if (L[b] - L[a]) * away <= 0:
            errors.append(f"{b} is not further from the background than {a}")

    for s in ["foreground", "foreground-bright"] + [r for role in v.ROLES for r in (role, f"{role}-bright")]:
        c = v.contrast(colors[s], bg)
        if c < AA_TEXT:
            errors.append(f"{s} on background is {c:.2f}:1, want >= {AA_TEXT}")

    for role in v.ROLES + ["foreground"]:
        n, b = role, f"{role}-bright"
        if (L[b] - L[n]) * away <= 0:
            errors.append(f"{b} is not further from the background than {n} in lightness")
        if v.contrast(colors[b], bg) <= v.contrast(colors[n], bg):
            errors.append(f"{b} does not contrast more with the background than {n}")
    return errors


def main():
    failed = 0
    count = 0
    warned = 0
    close = 0
    for d in v.theme_dirs():
        for variant in v.POLARITIES:
            count += 1
            t = v.load(d / f"{variant}.toml")
            for e in audit(t["colors"], t.get("polarity")):
                print(f"  FAIL {d.name}/{variant}.toml: {e}")
                failed += 1
            for a, b, de in v.too_close(t["colors"]):
                close += 1
                if "--verbose" in sys.argv:
                    print(f"  warn {d.name}/{variant}.toml: {a} and {b} are {de / v.JND:.1f} JND apart")
            for slot, c, b in v.shortfalls(t["colors"]):
                if slot == "background-bright":
                    warned += 1
                    if "--verbose" in sys.argv:
                        where = f"{d.name}/{variant}.toml"
                        fixed = v.correct_palette(t["colors"])[0][slot]
                        print(f"  warn {where}: {slot} {c:.2f}:1 < {b}:1, corrected to {fixed}")
    if failed:
        return 1
    print(f"  ok   {count} variants pass ordering, WCAG AA text and bright > normal")
    print(
        f"  warn {warned} variants have background-bright below {v.SUBTLE}:1"
        " (corrected at runtime; --verbose lists them)"
    )
    print(f"  warn {close} color pairs closer than {v.DISTINCT / v.JND:.0f} JND (--verbose lists them)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
