"""The vogix2 reference: every number the design system states comes from here.

This is not the runtime -- vogix implements the spec. It is the executable
form of docs/design-system.md, small enough to read in one sitting, so the
spec's worked examples, the conformance vectors and the theme audit can all be
checked mechanically instead of trusted. Standard library only.

Sources (docs/research/notes/ explains each choice):
  - sRGB transfer function and the Oklab matrices: `[[source: ottosson-oklab]]`
    ("Converting from linear sRGB to Oklab").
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


# ── Oklab (Ottosson) ──────────────────────────────────────────────────────────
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
    # WCAG 2.1 "relative luminance" (`[[source: wcag21]]`), over the sRGB
    # transfer function.
    r, g, b = (to_linear(v) for v in hex_to_srgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(x, y):
    a, b = sorted((relative_luminance(x), relative_luminance(y)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# ── the scale ─────────────────────────────────────────────────────────────────
#
# Every scale runs through three of the theme's colors: `background` at level
# -steps, the color at level 0, its bright at level +steps. Levels below 0 are
# tints (fills, the dark half of a blink); levels above 0 are emphasis. The
# step count is the consumer's choice; 10 is the default.
STEPS = 10


def mix(a, b, t):
    """The point t (0..1) on the straight Oklab line from `a` to `b`, as hex.

    Gamut-mapped to sRGB. t = 0 and t = 1 return `a` and `b` exactly, so a
    scale always passes through the theme's own colors.
    """
    if not 0 <= t <= 1:
        raise ValueError(f"t = {t} is outside 0..1")
    if t == 0:
        return a.lower()
    if t == 1:
        return b.lower()
    x, y = hex_to_oklab(a), hex_to_oklab(b)
    return oklab_to_hex(tuple(p + (q - p) * t for p, q in zip(x, y)))


def level(colors, name, j, steps=STEPS):
    """Level j (-steps..+steps) of scale `name` in a vogix2 palette.

    Below 0: |j|/steps of the way from `name` toward `background`.
    Above 0: j/steps of the way from `name` toward `name-bright`.
    For the background scale the lower half is the background itself.
    """
    if steps < 1 or not -steps <= j <= steps:
        raise ValueError(f"level {j} of ±{steps}")
    toward = colors["background"] if j < 0 else colors[f"{name}-bright"]
    return mix(colors[name], toward, abs(j) / steps)


def scale(colors, name, steps=STEPS):
    """Levels -steps..+steps of scale `name`, in order (2 * steps + 1 colors)."""
    return [level(colors, name, j, steps) for j in range(-steps, steps + 1)]


def pulse(colors, name, steps=STEPS):
    """One loop period of a pulse: levels 0, 1 .. +steps .. 1 (2 * steps frames).

    Played on repeat it is seamless: the next period starts at 0 again.
    """
    return [level(colors, name, j, steps) for j in [*range(0, steps + 1), *range(steps - 1, 0, -1)]]


def blink(colors, name, steps=STEPS):
    """One loop period of a blink: levels -steps .. +steps .. -steps+1
    (4 * steps frames), passing through the color at 0 both ways."""
    js = [*range(-steps, steps + 1), *range(steps - 1, -steps, -1)]
    return [level(colors, name, j, steps) for j in js]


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


def ends_through(color, t, polarity):
    """The (normal, bright) of the scale on which `color` sits at fraction t
    (0..1) of the way from normal to bright.

    Every derived scale follows the bright rule, so it is fixed by its
    normal's lightness Ln: its bright is at Ln + (T - Ln)/3 (T = 1 on a dark
    theme, 0 on a light one), and fraction t at Ln + (T - Ln) * s with
    s = t/3. Solving for Ln puts fraction t on `color`'s lightness:
    Ln = (L - T*s) / (1 - s), clamped to 0..1. Hue and chroma are `color`'s;
    both ends are gamut-mapped. At t = 0 the normal is `color` itself; at
    t = 1 the bright is.
    """
    L, C, h = oklab_to_oklch(hex_to_oklab(color))
    target = 1.0 if polarity == "dark" else 0.0
    s = t * BRIGHT_FRACTION
    ln = min(1.0, max(0.0, (L - target * s) / (1 - s)))
    lb = ln + (target - ln) * BRIGHT_FRACTION
    normal = color.lower() if t == 0 else oklab_to_hex(oklch_to_oklab((ln, C, h)))
    bright = color.lower() if t == 1 else oklab_to_hex(oklch_to_oklab((lb, C, h)))
    return normal, bright


def correct(color, background, bar):
    """`color` moved away from the background just far enough to reach `bar`
    (WCAG contrast) on it: same Oklab hue and chroma, lightness moved toward
    the far extreme (white on a dark background, black on a light one) by the
    smallest amount that passes, found by bisection to 1e-4 in lightness, then
    gamut-mapped. Returns `color` unchanged if it already passes.
    """
    if contrast(color, background) >= bar:
        return color.lower()
    L, C, h = oklab_to_oklch(hex_to_oklab(color))
    target = 1.0 if hex_to_oklab(background)[0] < 0.5 else 0.0
    lo, hi = 0.0, 1.0  # fraction of the way from L to the extreme
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2
        if contrast(oklab_to_hex(oklch_to_oklab((L + (target - L) * mid, C, h))), background) >= bar:
            hi = mid
        else:
            lo = mid
    return oklab_to_hex(oklch_to_oklab((L + (target - L) * hi, C, h)))


# ── legibility bars and runtime correction ────────────────────────────────────
#
# Every stored color has a contrast bar against `background` (WCAG 2.1):
# text 4.5:1 (AA), `background-bright` 3:1 (subtle text such as comments;
# WCAG's bar for large text and UI). A consumer either accepts a palette as
# is, warning about each shortfall, or corrects it with `correct_palette`.
# Theme files are never rewritten.
SUBTLE = 3.0


def bar(slot):
    """The contrast bar `slot` must reach on the background (None: no bar)."""
    if slot == "background":
        return None
    return SUBTLE if slot == "background-bright" else AA_TEXT


def shortfalls(colors):
    """[(slot, contrast, bar)] for every stored color below its bar."""
    bg = colors["background"]
    out = []
    for s in SLOTS:
        b = bar(s)
        if b is not None and contrast(colors[s], bg) < b:
            out.append((s, contrast(colors[s], bg), b))
    return out


def correct_palette(colors):
    """The palette with every shortfall corrected: returns (colors, changes).

    1. Each color below its bar is moved just far enough (`correct`).
    2. Then each bright that is not more prominent than its (corrected)
       normal -- further from the background in lightness and in contrast --
       is re-derived from the normal (`derive_bright`).
    `changes` is [(slot, before, after)].
    """
    bg = colors["background"]
    polarity = polarity_of(bg, colors["foreground"])
    away = 1 if polarity == "dark" else -1
    out = dict(colors)
    for s in SLOTS:
        b = bar(s)
        if b is not None:
            out[s] = correct(out[s], bg, b)
    for name in SCALES[1:]:
        n, br = out[name], out[f"{name}-bright"]
        further = (hex_to_oklab(br)[0] - hex_to_oklab(n)[0]) * away > 0
        if not (further and contrast(br, bg) > contrast(n, bg)):
            out[f"{name}-bright"] = derive_bright(n, polarity)
    changes = [(s, colors[s].lower(), out[s]) for s in SLOTS if out[s] != colors[s].lower()]
    return out, changes


# Colors that must stay distinguishable: the six roles from each other and
# from `foreground`, and every color from its bright. Closer than this in
# deltaEOK (two JND) is warned about, never corrected: which color should
# move is a design decision.
DISTINCT = 2 * JND


def too_close(colors):
    """[(slot a, slot b, deltaEOK)] for every pair that should be
    distinguishable but is closer than DISTINCT."""
    pairs = [(a, b) for i, a in enumerate(ROLES + ["foreground"]) for b in (ROLES + ["foreground"])[i + 1 :]]
    pairs += [(n, f"{n}-bright") for n in SCALES[1:]]
    out = []
    for a, b in pairs:
        d = delta_eok(hex_to_oklab(colors[a]), hex_to_oklab(colors[b]))
        if d < DISTINCT:
            out.append((a, b, d))
    return out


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
    """ "dark" when the background's Oklab lightness is below the foreground's."""
    return "dark" if hex_to_oklab(background)[0] < hex_to_oklab(foreground)[0] else "light"


AA_TEXT = 4.5
# base16 placement always resolves to tenths of the normal -> bright span,
# whatever step count a consumer later renders, so one base16 theme imports
# to one set of 16 colors everywhere.
PLACEMENT_STEPS = 10


def import_base16(colors):
    """base16 -> vogix2, using the whole palette.

    base16 has one color per role and says nothing about where on the role's
    scale it sits. The palette decides:

    1. Its greys `base00` -> `base07` are the lightness ruler. The role color's
       Oklab lightness along that span, clamped to 0..1, rounded half up to
       tenths, gives its level j in 0..10.
    2. Both ends are built so level j is the given color (`ends_through`).
    3. Guard: if the built normal is below WCAG AA (4.5:1) on the background,
       j moves toward 0 until it passes -- or reaches 0, where the given color
       is the normal itself (and the theme may then fail the audit).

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
        j = math.floor(t * PLACEMENT_STEPS + 0.5)
        while True:
            normal, bright = ends_through(given, j / PLACEMENT_STEPS, polarity)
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
    """Top-level directories holding a night.toml or day.toml, sorted.
    (validate-themes.py fails on any other top-level directory not listed as
    non-theme.)"""
    return sorted(
        p for p in root.iterdir() if p.is_dir() and any((p / f"{v}.toml").exists() for v in POLARITIES)
    )


def load(path):
    with open(path, "rb") as f:
        return tomllib.load(f)
