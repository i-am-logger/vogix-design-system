"""The vogix2 reference: every number the design system states comes from here.

This is not the runtime -- vogix implements the spec. It is the executable
form of docs/design-system.md, small enough to read in one sitting, so the
spec's worked examples, the conformance vectors and the theme audit can all be
checked mechanically instead of trusted. Standard library only.

Sources (docs/research/notes/ explains each choice):
  - sRGB transfer function and the Oklab matrices: `[[source: ottosson-oklab]]`
    ("Converting from linear sRGB to Oklab", matrices updated 2021-01-25).
    The transfer function thresholds match `[[source: css-color-4]]` section 19.
  - Gamut mapping: `[[source: css-color-4]]` section 14.2.2, binary search with
    local MINDE, deltaEOK, JND 0.02, epsilon 0.0001.
  - Contrast: `[[source: wcag21]]`, "relative luminance" and "contrast ratio".
"""

import math
from pathlib import Path

import tomllib

# ── the vogix2 slots, by ANSI number ─────────────────────────────────────────
#
# ANSI n is a scale's normal end, ANSI n+8 its bright end. Names are roles,
# never hues: the hue that fills a role is the theme's choice.
SCALES = [
    "background",  # 0 / 8
    "danger",  # 1 / 9
    "success",  # 2 / 10
    "warning",  # 3 / 11
    "link",  # 4 / 12
    "highlight",  # 5 / 13
    "active",  # 6 / 14
    "foreground",  # 7 / 15
]
SLOTS = SCALES + [f"{s}-bright" for s in SCALES]  # index == ANSI number
ROLES = SCALES[1:7]  # the six functional scales
POLARITIES = {"night": "dark", "day": "light"}


# ── hex ───────────────────────────────────────────────────────────────────────
def hex_to_srgb(h):
    h = h.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"not #rrggbb: {h!r}")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


def srgb_to_hex(c):
    """Encoded sRGB in [0, 1] to #rrggbb, rounding half up per channel."""
    return "#" + "".join(f"{min(255, max(0, math.floor(v * 255 + 0.5))):02x}" for v in c)


# ── sRGB transfer function ────────────────────────────────────────────────────
def to_linear(v):
    return v / 12.92 if abs(v) <= 0.04045 else math.copysign(((abs(v) + 0.055) / 1.055) ** 2.4, v)


def to_encoded(v):
    return 12.92 * v if abs(v) <= 0.0031308 else math.copysign(1.055 * abs(v) ** (1 / 2.4) - 0.055, v)


# ── Oklab (Ottosson 2020, matrices of 2021-01-25) ─────────────────────────────
def linear_srgb_to_oklab(c):
    r, g, b = c
    lms = (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b,
    )
    l_, m_, s_ = (math.copysign(abs(x) ** (1 / 3), x) for x in lms)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def oklab_to_linear_srgb(lab):
    L, a, b = lab
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    lc, mc, sc = l_**3, m_**3, s_**3
    return (
        +4.0767416621 * lc - 3.3077115913 * mc + 0.2309699292 * sc,
        -1.2684380046 * lc + 2.6097574011 * mc - 0.3413193965 * sc,
        -0.0041960863 * lc - 0.7034186147 * mc + 1.7076147010 * sc,
    )


def hex_to_oklab(h):
    return linear_srgb_to_oklab(tuple(to_linear(v) for v in hex_to_srgb(h)))


def oklab_to_oklch(lab):
    L, a, b = lab
    return (L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)


def oklch_to_oklab(lch):
    L, C, h = lch
    return (L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h)))


def delta_eok(x, y):
    """deltaEOK: Euclidean distance in Oklab (CSS Color 4, section 20.3)."""
    return math.dist(x, y)


# ── gamut mapping (CSS Color 4 section 14.2.2) ────────────────────────────────
JND = 0.02
EPSILON = 0.0001


def _oklch_to_encoded(lch):
    return tuple(to_encoded(v) for v in oklab_to_linear_srgb(oklch_to_oklab(lch)))


def _in_gamut(rgb, eps=1e-6):
    return all(-eps <= v <= 1 + eps for v in rgb)


def _clip(rgb):
    return tuple(min(1.0, max(0.0, v)) for v in rgb)


def _encoded_to_oklab(rgb):
    return linear_srgb_to_oklab(tuple(to_linear(v) for v in rgb))


def gamut_map(lab):
    """An Oklab color to encoded sRGB in [0, 1], by binary search with local MINDE."""
    L, C, h = oklab_to_oklch(lab)
    if L >= 1:
        return (1.0, 1.0, 1.0)
    if L <= 0:
        return (0.0, 0.0, 0.0)
    current = (L, C, h)
    rgb = _oklch_to_encoded(current)
    if _in_gamut(rgb):
        return _clip(rgb)
    clipped = _clip(rgb)
    if delta_eok(_encoded_to_oklab(clipped), oklch_to_oklab(current)) < JND:
        return clipped
    lo, hi, lo_in_gamut = 0.0, C, True
    while hi - lo > EPSILON:
        chroma = (lo + hi) / 2
        current = (L, chroma, h)
        rgb = _oklch_to_encoded(current)
        if lo_in_gamut and _in_gamut(rgb):
            lo = chroma
            continue
        clipped = _clip(rgb)
        e = delta_eok(_encoded_to_oklab(clipped), oklch_to_oklab(current))
        if e < JND:
            if JND - e < EPSILON:
                return clipped
            lo_in_gamut = False
            lo = chroma
        else:
            hi = chroma
    return clipped


def oklab_to_hex(lab):
    return srgb_to_hex(gamut_map(lab))


# ── WCAG 2.1 contrast ─────────────────────────────────────────────────────────
def relative_luminance(h):
    # WCAG 2.1 "relative luminance" (`[[source: wcag21]]`) now uses sRGB's
    # 0.04045 threshold; older copies wrote 0.03928. No 8-bit
    # value lies between them (10/255 = 0.0392, 11/255 = 0.0431), so for hex
    # input the two definitions agree exactly.
    r, g, b = (to_linear(v) for v in hex_to_srgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(x, y):
    a, b = sorted((relative_luminance(x), relative_luminance(y)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# ── the scale ─────────────────────────────────────────────────────────────────
#
# Every scale runs through three of the theme's colors: `background` at level
# -STEPS, the slot's normal at level 0, its bright at level +STEPS. Levels below
# 0 are tints (fills, backgrounds, the dark half of a blink); levels above 0 are
# emphasis. STEPS is the consumer's choice; 10 is the default.
STEPS = 10


def between(a, b, k, n):
    """Point k (1..n) on the straight Oklab line from `a` (k = 1) to `b` (k = n).

    The point (k-1)/(n-1) along the line, gamut-mapped to sRGB. The ends are
    returned as given, so a scale always passes through the theme's own colors
    exactly.
    """
    if n < 2 or not 1 <= k <= n:
        raise ValueError(f"point {k} of {n}")
    if k == 1:
        return a.lower()
    if k == n:
        return b.lower()
    t = (k - 1) / (n - 1)
    x, y = hex_to_oklab(a), hex_to_oklab(b)
    return oklab_to_hex(tuple(p + (q - p) * t for p, q in zip(x, y)))


def segment(a, b, n):
    return [between(a, b, k, n) for k in range(1, n + 1)]


def level(colors, name, j, steps=STEPS):
    """Level j (-steps..+steps) of scale `name` in a vogix2 palette.

    -steps is `background`, 0 is `name`, +steps is `name-bright`; each half is
    `steps` equal Oklab steps. For the background scale the lower half is the
    background itself.
    """
    if steps < 1 or not -steps <= j <= steps:
        raise ValueError(f"level {j} of ±{steps}")
    bg, normal, bright = colors["background"], colors[name], colors[f"{name}-bright"]
    if j <= 0:
        return between(bg, normal, j + steps + 1, steps + 1)
    return between(normal, bright, j + 1, steps + 1)


def scale(colors, name, steps=STEPS):
    """Levels -steps..+steps of scale `name`, in order (2 * steps + 1 colors)."""
    return [level(colors, name, j, steps) for j in range(-steps, steps + 1)]


def pulse(colors, name, steps=STEPS):
    """One pulse as frames: normal -> bright -> normal (levels 0..+steps..0)."""
    up = [level(colors, name, j, steps) for j in range(0, steps + 1)]
    return up + up[-2::-1]


def blink(colors, name, steps=STEPS):
    """One blink as frames: -steps -> +steps -> -steps, through the normal."""
    up = scale(colors, name, steps)
    return up + up[-2::-1]


def place(color, normal, bright, n):
    """Where a foreign color sits on a normal -> bright segment of n points:
    (point, deltaEOK to it), by Oklab lightness between the ends, clamped."""
    lc, ln, lb = hex_to_oklab(color)[0], hex_to_oklab(normal)[0], hex_to_oklab(bright)[0]
    t = 0.0 if lb == ln else min(1.0, max(0.0, (lc - ln) / (lb - ln)))
    k = round(t * (n - 1)) + 1
    return k, delta_eok(hex_to_oklab(color), hex_to_oklab(between(normal, bright, k, n)))


BRIGHT_FRACTION = 1 / 3


def derive_bright(normal, polarity):
    """A bright end for a role that has only its normal color.

    Same Oklab hue and chroma as `normal`; lightness moves a third of the
    remaining way toward the polarity's extreme -- white on a dark theme,
    black on a light one -- then gamut-mapped. "Bright" therefore always means
    more prominent against the background, and a color already near the
    extreme moves less than one far from it.
    """
    L, C, h = oklab_to_oklch(hex_to_oklab(normal))
    target = 1.0 if polarity == "dark" else 0.0
    return oklab_to_hex(oklch_to_oklab((L + (target - L) * BRIGHT_FRACTION, C, h)))


def ends_through(color, k, n, polarity):
    """The (normal, bright) of the scale on which `color` is level k of n.

    Generalises `derive_bright` (k = 1: the color is the normal end). Every
    scale follows the same bright rule, so a scale is fixed by its normal's
    lightness Ln: its bright sits at Ln + (T - Ln)/3 (T = 1 dark, 0 light),
    and level k at Ln + (T - Ln) * s with s = (k-1)/(n-1)/3. Solving that for
    Ln puts level k on `color`'s lightness; hue and chroma are `color`'s.
    """
    L, C, h = oklab_to_oklch(hex_to_oklab(color))
    target = 1.0 if polarity == "dark" else 0.0
    s = (k - 1) / (n - 1) * BRIGHT_FRACTION
    ln = min(1.0, max(0.0, (L - target * s) / (1 - s)))
    lb = ln + (target - ln) * BRIGHT_FRACTION
    normal = color.lower() if k == 1 else oklab_to_hex(oklch_to_oklab((ln, C, h)))
    bright = color.lower() if k == n else oklab_to_hex(oklch_to_oklab((lb, C, h)))
    return normal, bright


# ── importing foreign schemes ─────────────────────────────────────────────────
#
# base16, base24 and ANSI name their slots by hue. Each hue slot already has an
# ANSI number -- base16's own styling guide says so (`[[source: base16-styling]]`,
# the "ANSI" column; base24's in `[[source: base24-styling]]`) -- and a vogix2
# slot IS an ANSI number, so the import goes through it. The hue -> role step
# is the conventional one (ANSI 1 red -> danger, 2 green -> success, ...); a
# theme that wants another convention states its colors as vogix2 directly.
ANSI_FROM_BASE16 = {
    0: "base00", 1: "base08", 2: "base0B", 3: "base0A", 4: "base0D", 5: "base0E",
    6: "base0C", 7: "base05", 8: "base03", 15: "base07",
}  # fmt: skip
BASE24_BRIGHTS = {9: "base12", 10: "base14", 11: "base13", 12: "base16", 13: "base17", 14: "base15"}


def polarity_of(background, foreground):
    return "dark" if hex_to_oklab(background)[0] < hex_to_oklab(foreground)[0] else "light"


AA_TEXT = 4.5


def import_base16(colors, steps=STEPS):
    """base16 -> vogix2, using the whole palette.

    base16 has one color per role and says nothing about where on the role's
    scale it sits: it may be the normal end, the bright end, or any level
    between. The palette decides. Its eight greys, `base00` -> `base07`, are the
    theme's own lightness ruler: a role color's Oklab lightness measured along
    that span, clamped, gives its level j (0..steps). The role's ends are then
    built so that level j is the given color (`ends_through`).

    Guard: the normal end is text, so if placing the color at j would leave
    the normal below WCAG AA (4.5:1) on the background, j moves toward 0 until
    it passes -- or reaches 0, where the given color is the normal itself.
    Returns (vogix2 colors, the level each role's given color was placed at).
    """
    c = {k.lower(): val.lower() for k, val in colors.items()}
    out = {SLOTS[ansi]: c[key.lower()] for ansi, key in ANSI_FROM_BASE16.items()}
    polarity = polarity_of(out["background"], out["foreground"])
    l0, l7 = hex_to_oklab(c["base00"])[0], hex_to_oklab(c["base07"])[0]
    levels = {}
    for role in ROLES:
        given = out[role]
        t = 0.0 if l7 == l0 else min(1.0, max(0.0, (hex_to_oklab(given)[0] - l0) / (l7 - l0)))
        j = round(t * steps)
        while True:
            normal, bright = ends_through(given, j + 1, steps + 1, polarity)
            if j == 0 or contrast(normal, out["background"]) >= AA_TEXT:
                break
            j -= 1
        out[role], out[f"{role}-bright"] = normal, bright
        levels[role] = j
    return {s: out[s] for s in SLOTS}, levels


def import_base24(colors):
    """base24 -> vogix2: every slot has a source, nothing is derived."""
    c = {k.lower(): val.lower() for k, val in colors.items()}
    keys = {**ANSI_FROM_BASE16, **BASE24_BRIGHTS}
    return {SLOTS[ansi]: c[keys[ansi].lower()] for ansi in range(16)}


def import_ansi16(colors):
    """ANSI 16 (keys color00..color15) -> vogix2: the identity on ANSI numbers."""
    c = {k.lower(): val.lower() for k, val in colors.items()}
    return {SLOTS[i]: c[f"color{i:02d}"] for i in range(16)}


# ── theme files ───────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent


def theme_dirs(root=ROOT):
    """Top-level directories holding a night.toml or day.toml, sorted."""
    return sorted(
        p for p in root.iterdir() if p.is_dir() and any((p / f"{v}.toml").exists() for v in POLARITIES)
    )


def load(path):
    with open(path, "rb") as f:
        return tomllib.load(f)
