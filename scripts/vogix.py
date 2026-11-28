"""Reference implementation of the Vogix design system (docs/design-system.md).

This is not the runtime: the Vogix app implements the specification. The
worked examples, the conformance vectors and the theme audit are generated
from this module. Standard library only.

Sources (docs/research/notes/ explains each choice):
  - sRGB transfer function: `[[source: css-color-4]]` section 19 (the
    IEC 61966-2-1 function).
  - Oklab matrices: `[[source: ottosson-oklab]]` ("Converting from linear sRGB
    to Oklab").
  - Gamut mapping: `[[source: css-color-4]]` section 14.2.2, binary search with
    local MINDE, deltaEOK, JND 0.02, epsilon 0.0001.
  - Contrast: `[[source: wcag21]]`, "relative luminance" and "contrast ratio".
"""

import math
import re
from pathlib import Path

import tomllib

# The version of the specification this reference implements. Releases are
# tagged `v<VERSION>` on main, here, and pushed.
VERSION = "1.0.0-unstable.3"

# ── slots, by ANSI number ─────────────────────────────────────────────────────
#
# ANSI n (0-7) is a color; ANSI n + 8 is its bright. Names are roles, never
# hues: the hue that fills a role is the theme's choice.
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
ROLES = SCALES[1:7]  # the six functional roles
POLARITIES = {"night": "dark", "day": "light"}


# ── hex ───────────────────────────────────────────────────────────────────────
HEX = re.compile(r"^#?[0-9a-fA-F]{6}$")


def normalize(h):
    """`#rrggbb` or `rrggbb`, any case, to lowercase `#rrggbb`."""
    if not isinstance(h, str) or not HEX.match(h):
        raise ValueError(f"not a #rrggbb color: {h!r}")
    return "#" + h.lstrip("#").lower()


def hex_to_srgb(h):
    h = normalize(h)
    return tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))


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
    """WCAG 2.1 relative luminance (`[[source: wcag21]]`)."""
    r, g, b = (to_linear(v) for v in hex_to_srgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(x, y):
    """WCAG 2.1 contrast ratio, the lighter luminance over the darker."""
    a, b = sorted((relative_luminance(x), relative_luminance(y)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# ── polarity ──────────────────────────────────────────────────────────────────
def polarity_of(background, foreground):
    """ "dark" when the background's Oklab lightness is below the foreground's,
    otherwise "light". The single definition of dark and light."""
    return "dark" if hex_to_oklab(background)[0] < hex_to_oklab(foreground)[0] else "light"


def extreme(polarity):
    """The Oklab lightness of the polarity's far extreme: white (1) on a dark
    palette, black (0) on a light one."""
    if polarity not in ("dark", "light"):
        raise ValueError(f'polarity must be "dark" or "light", not {polarity!r}')
    return 1.0 if polarity == "dark" else 0.0


# ── the scale ─────────────────────────────────────────────────────────────────
#
# Every scale runs through three stored colors: `background` at level -steps,
# the color at level 0, its bright at level +steps. Levels below 0 are tints;
# levels above 0 are emphasis. The step count is the consumer's choice; 10 is
# the default.
STEPS = 10


def mix(a, b, t):
    """The point t (0..1) on the straight Oklab line from `a` to `b`, as hex.

    Gamut-mapped to sRGB. t = 0 and t = 1 return `a` and `b` exactly.
    """
    if not 0 <= t <= 1:
        raise ValueError(f"t = {t} is outside 0..1")
    if t == 0:
        return normalize(a)
    if t == 1:
        return normalize(b)
    x, y = hex_to_oklab(a), hex_to_oklab(b)
    return oklab_to_hex(tuple(p + (q - p) * t for p, q in zip(x, y)))


NEAR_EXTREME = {"dark": "#000000", "light": "#ffffff"}
SUNKEN = 0.5  # how far background[-steps] runs toward the near extreme


def level(colors, name, j, steps=STEPS, polarity=None):
    """Level j (-steps..+steps) of scale `name` in a palette.

    Below 0: |j|/steps of the way from `name` toward `background`.
    Above 0: j/steps of the way from `name` toward `name-bright`.
    The background scale has nothing below `background`, so below 0 it runs
    toward the near extreme of the declared `polarity` (black for dark, white
    for light), reaching half way at -steps: sunken surfaces.
    """
    if steps < 1 or not -steps <= j <= steps:
        raise ValueError(f"level {j} of ±{steps}")
    if name == "background" and j < 0:
        if polarity not in NEAR_EXTREME:
            raise ValueError(f"background[{j}] needs the palette's polarity, not {polarity!r}")
        return mix(colors["background"], NEAR_EXTREME[polarity], SUNKEN * -j / steps)
    toward = colors["background"] if j < 0 else colors[f"{name}-bright"]
    return mix(colors[name], toward, abs(j) / steps)


NAME = re.compile(r"^(?P<slot>[a-z]+)(?:\[(?P<level>0|[+-][1-9][0-9]*)\])?$")


def resolve(colors, name, steps=STEPS, polarity=None):
    """The color a name refers to.

    A name is a slot (`danger`, `danger-bright`) or a color with a level in
    brackets: `danger[-8]`, `danger[0]`, `danger[+3]`. A nonzero level carries
    its sign. Levels count in the consumer's step count; `danger[0]` is
    `danger` and `danger[+steps]` is `danger-bright`.
    """
    if name in SLOTS:
        return normalize(colors[name])
    m = NAME.match(name)
    if not m or m["slot"] not in SCALES or m["level"] is None:
        raise ValueError(f"not a slot or level name: {name!r}")
    return level(colors, m["slot"], int(m["level"]), steps, polarity)


def scale(colors, name, steps=STEPS, polarity=None):
    """Levels -steps..+steps of scale `name`, in order (2 * steps + 1 colors)."""
    return [level(colors, name, j, steps, polarity) for j in range(-steps, steps + 1)]


def pulse(colors, name, steps=STEPS, polarity=None):
    """One loop period of a pulse: levels 0, 1 .. +steps .. 1 (2 * steps frames).
    Played on repeat it is seamless."""
    return [level(colors, name, j, steps, polarity) for j in [*range(0, steps + 1), *range(steps - 1, 0, -1)]]


def blink(colors, name, steps=STEPS, polarity=None):
    """One loop period of a blink: levels -steps .. +steps .. -steps + 1
    (4 * steps frames). Played on repeat it is seamless."""
    js = [*range(-steps, steps + 1), *range(steps - 1, -steps, -1)]
    return [level(colors, name, j, steps, polarity) for j in js]


# ── the bright rule ───────────────────────────────────────────────────────────
BRIGHT_FRACTION = 1 / 3


LIGHT_STEPS = range(20, 51)  # a light bright is 0.020 .. 0.050 darker, in thousandths of Oklab L
WARM_FLOOR = 0.40  # no warm color (hue 35..110 deg, C >= 0.05) in a light palette is darker: it reads brown


def derive_bright(normal, polarity):
    """A bright for a color that has only its normal.

    Dark palette: the normal's Oklab hue and chroma; lightness moved a third
    of the remaining way toward white, then gamut-mapped.
    Light palette: more prominent through chroma, not darkness. For dL =
    0.020, 0.021 .. 0.050, the bright is (L - dL, C + sqrt(0.04^2 - dL^2), h)
    (the chroma term 0 once dL >= 0.04), so it is two JND from the normal at
    the same hue; the first that is inside the sRGB gamut and, rounded, lower
    in luminance than the normal and still two JND from it is taken. If none is, (L - 0.05, C, h),
    gamut-mapped.
    """
    L, C, h = oklab_to_oklch(hex_to_oklab(normal))
    if polarity == "light":
        y = relative_luminance(normal)
        for i in LIGHT_STEPS:
            dl = i / 1000
            lch = (L - dl, C + math.sqrt(max(0.0, DISTINCT**2 - dl**2)), h)
            if _in_gamut(_oklch_to_encoded(lch)):
                bright = oklab_to_hex(oklch_to_oklab(lch))
                if (
                    relative_luminance(bright) < y
                    and delta_eok(hex_to_oklab(bright), hex_to_oklab(normal)) >= DISTINCT
                ):
                    return bright
        return oklab_to_hex(oklch_to_oklab((L - LIGHT_STEPS[-1] / 1000, C, h)))
    target = extreme(polarity)
    return oklab_to_hex(oklch_to_oklab((L + (target - L) * BRIGHT_FRACTION, C, h)))


PLACEMENT_SOLVE = 64  # halvings of the light-palette placement bisection


def ends_through(color, t, polarity, solve=None):
    """The (normal, bright) of the scale on which `color` sits at fraction t
    (0..1) of the way from normal to bright, under the bright rule.

    With T the polarity's extreme and k = t/3, the normal's lightness is
    Ln = (L - T*k) / (1 - k), clamped to 0..1, and the bright's is
    Ln + (T - Ln)/3, both at `color`'s hue and chroma, gamut-mapped. At t = 0
    the normal is `color`; at t = 1 the bright is.
    """
    if polarity == "light":
        # Bisection on the normal's lightness Ln, at color's hue and chroma, in
        # [L, min(1, L + 0.06)]: the point t along normal -> bright(normal)
        # has color's lightness. A fixed number of halvings; the lower end wins.
        L, C, h = oklab_to_oklch(hex_to_oklab(color))
        lo, hi = L, min(1.0, L + 0.06)
        for _ in range(solve or PLACEMENT_SOLVE):
            mid = (lo + hi) / 2
            n = oklab_to_hex(oklch_to_oklab((mid, C, h)))
            lb = hex_to_oklab(derive_bright(n, polarity))[0]
            if mid + t * (lb - mid) < L:
                lo = mid
            else:
                hi = mid
        normal = normalize(color) if t == 0 else oklab_to_hex(oklch_to_oklab((lo, C, h)))
        bright = normalize(color) if t == 1 else derive_bright(normal, polarity)
        return normal, bright
    L, C, h = oklab_to_oklch(hex_to_oklab(color))
    target = extreme(polarity)
    k = t * BRIGHT_FRACTION
    ln = min(1.0, max(0.0, (L - target * k) / (1 - k)))
    lb = ln + (target - ln) * BRIGHT_FRACTION
    normal = normalize(color) if t == 0 else oklab_to_hex(oklch_to_oklab((ln, C, h)))
    bright = normalize(color) if t == 1 else oklab_to_hex(oklch_to_oklab((lb, C, h)))
    return normal, bright


# ── legibility bars and runtime correction ────────────────────────────────────
#
# Every stored color except `background` has a contrast bar on `background`
# (WCAG 2.1): text 4.5:1 (AA); `background-bright` 3:1 (subtle text such as
# comments; WCAG's bar for large text and user-interface components). A
# consumer accepts a palette as is, warning about each shortfall, or corrects
# it with `correct_palette`. Theme files are never rewritten.
AA_TEXT = 4.5
SUBTLE = 3.0


def bar(slot):
    """The contrast bar `slot` must reach on the background (None: no bar)."""
    if slot == "background":
        return None
    return SUBTLE if slot == "background-bright" else AA_TEXT


def shortfalls(colors):
    """[(slot, contrast, bar)] for every stored color below its bar, in ANSI order."""
    bg = colors["background"]
    out = []
    for s in SLOTS:
        b = bar(s)
        if b is not None and contrast(colors[s], bg) < b:
            out.append((s, contrast(colors[s], bg), b))
    return out


def correct(color, background, bar_, polarity):
    """`color` moved away from the background just far enough to reach `bar_`.

    A color that already reaches the bar is returned unchanged. Otherwise the
    color keeps its Oklab hue and chroma and its lightness moves a fraction f
    of the way toward the polarity's extreme; f is bisected on [0, 1] until
    hi - lo <= 1e-4, and the result is the color at f = hi, gamut-mapped. If
    even f = 1 misses the bar, that color is returned and the shortfall
    remains (`shortfalls` reports it).
    """
    color = normalize(color)
    if contrast(color, background) >= bar_:
        return color
    L, C, h = oklab_to_oklch(hex_to_oklab(color))
    target = extreme(polarity)

    def at(f):
        return oklab_to_hex(oklch_to_oklab((L + (target - L) * f, C, h)))

    lo, hi = 0.0, 1.0
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2
        if contrast(at(mid), background) >= bar_:
            hi = mid
        else:
            lo = mid
    return at(hi)


def more_prominent(bright, normal, background, polarity):
    """True when `bright` is further from the background than `normal` in
    Oklab lightness (in the polarity's direction) and in WCAG contrast."""
    away = 1 if polarity == "dark" else -1
    further = (hex_to_oklab(bright)[0] - hex_to_oklab(normal)[0]) * away > 0
    return further and contrast(bright, background) > contrast(normal, background)


def correct_palette(colors):
    """The palette with every shortfall corrected: returns (colors, changes).

    1. Each slot with a bar, in ANSI order, is corrected (`correct`).
    2. Then, for each color except `background`, a bright that is not more
       prominent than its corrected normal is replaced by the bright rule
       applied to that normal. A replaced bright is not corrected again.
    `background` is never changed. `changes` is [(slot, before, after)] in
    ANSI order. A bar unreachable even at the extreme leaves a shortfall in
    the result, which the consumer reports.
    """
    given = {s: normalize(colors[s]) for s in SLOTS}
    bg = given["background"]
    polarity = polarity_of(bg, given["foreground"])
    out = dict(given)
    for s in SLOTS:
        b = bar(s)
        if b is not None:
            out[s] = correct(out[s], bg, b, polarity)
    for name in SCALES[1:]:
        if not more_prominent(out[f"{name}-bright"], out[name], bg, polarity):
            out[f"{name}-bright"] = derive_bright(out[name], polarity)
    changes = [(s, given[s], out[s]) for s in SLOTS if out[s] != given[s]]
    return out, changes


# Colors that must stay distinguishable: the six functional roles from each
# other and from `foreground`, and each color other than `background` from its
# bright. Pairs closer than two JND are warned about, never corrected.
DISTINCT = 2 * JND


def distinct_pairs():
    """The pairs checked by `too_close`, in order: every pair of danger,
    success, warning, link, highlight, active and foreground (ANSI order,
    lower first), then each of danger .. foreground with its bright."""
    named = ROLES + ["foreground"]
    pairs = [(a, b) for i, a in enumerate(named) for b in named[i + 1 :]]
    return pairs + [(n, f"{n}-bright") for n in SCALES[1:]]


def too_close(colors):
    """[(slot a, slot b, deltaEOK)] for every pair of `distinct_pairs` whose
    deltaEOK is below DISTINCT."""
    out = []
    for a, b in distinct_pairs():
        d = delta_eok(hex_to_oklab(colors[a]), hex_to_oklab(colors[b]))
        if d < DISTINCT:
            out.append((a, b, d))
    return out


# ── importing other schemes ───────────────────────────────────────────────────
#
# base16, base24 and ANSI 16 name their slots by hue, and each of their slots
# for ANSI 0-15 carries that number in the scheme's styling guide
# (`[[source: base16-styling]]`, `[[source: base24-styling]]`). A vogix slot is
# an ANSI number, so the import maps through it, with the conventional hue ->
# role step (ANSI 1 red -> danger, 2 green -> success, ...).
ANSI_FROM_BASE16 = {
    0: "base00", 1: "base08", 2: "base0B", 3: "base0A", 4: "base0D", 5: "base0E",
    6: "base0C", 7: "base05", 8: "base03", 15: "base07",
}  # fmt: skip
BASE24_BRIGHTS = {9: "base12", 10: "base14", 11: "base13", 12: "base16", 13: "base17", 14: "base15"}
# base16 placement resolves to tenths of the normal -> bright span, whatever
# step count a consumer renders, so a base16 theme imports to one palette.
PLACEMENT_STEPS = 10


def _keyed(colors):
    return {k.lower(): normalize(val) for k, val in colors.items()}


def import_base16(colors):
    """base16 -> vogix: returns (palette, the level each role's color was placed at).

    base16 has one color per role and does not say where on the role's scale
    it sits. The palette places it:

    1. The span from `base00` to `base07` is the lightness ruler. The role
       color's Oklab lightness along it, clamped to 0..1, rounded half up to
       tenths, gives its level j in 0..10 (0 when the span is empty).
    2. Both ends are built through it (`ends_through`, at t = j/10).
    3. Guard: while j > 0 and the built normal is below 4.5:1 on the
       background, j decreases by 1 and both ends are rebuilt.
    """
    c = _keyed(colors)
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
    """base24 -> vogix: every slot has a source; nothing is computed."""
    c = _keyed(colors)
    keys = {**ANSI_FROM_BASE16, **BASE24_BRIGHTS}
    return {SLOTS[ansi]: c[keys[ansi].lower()] for ansi in range(16)}


def import_ansi16(colors):
    """ANSI 16 (keys color00..color15) -> vogix: the identity on ANSI numbers."""
    c = _keyed(colors)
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
