"""Properties of the reference. Everything the spec states rests on these."""

import re
import unittest

import vogix as v

# Ottosson's "Table of example XYZ and Oklab pairs", rounded to three decimals
# by the source itself. `[[source: ottosson-oklab]]`
OTTOSSON_XYZ_OKLAB = [
    ((0.950, 1.000, 1.089), (1.000, 0.000, 0.000)),
    ((1.000, 0.000, 0.000), (0.450, 1.236, -0.019)),
    ((0.000, 1.000, 0.000), (0.922, -0.671, 0.263)),
    ((0.000, 0.000, 1.000), (0.153, -1.415, -0.449)),
]

# M1 and M2 as published in the same post. The table is in XYZ, so this test
# checks the published matrices against the published pairs; the reference's
# linear-sRGB matrices are checked by the white, black and round-trip tests.
M1 = (
    (0.8189330101, 0.3618667424, -0.1288597137),
    (0.0329845436, 0.9293118715, 0.0361456387),
    (0.0482003018, 0.2643662691, 0.6338517070),
)
M2 = (
    (0.2104542553, 0.7936177850, -0.0040720468),
    (1.9779984951, -2.4285922050, 0.4505937099),
    (0.0259040371, 0.7827717662, -0.8086757660),
)


def xyz_to_oklab(xyz):
    lms = [sum(m * x for m, x in zip(row, xyz)) for row in M1]
    lms_ = [c ** (1 / 3) if c >= 0 else -((-c) ** (1 / 3)) for c in lms]
    return tuple(sum(m * x for m, x in zip(row, lms_)) for row in M2)


class Oklab(unittest.TestCase):
    def test_ottosson_reference_pairs(self):
        for xyz, want in OTTOSSON_XYZ_OKLAB:
            got = xyz_to_oklab(xyz)
            for g, w in zip(got, want):
                self.assertAlmostEqual(g, w, delta=0.0006, msg=f"{xyz} -> {got}, want {want}")

    def test_white_and_black(self):
        L, a, b = v.hex_to_oklab("#ffffff")
        self.assertAlmostEqual(L, 1.0, delta=1e-4)
        self.assertAlmostEqual(a, 0.0, delta=1e-4)
        self.assertAlmostEqual(b, 0.0, delta=1e-4)
        self.assertEqual(v.hex_to_oklab("#000000"), (0.0, 0.0, 0.0))

    def test_greys_are_achromatic(self):
        for i in range(256):
            _, C, _ = v.oklab_to_oklch(v.hex_to_oklab(f"#{i:02x}{i:02x}{i:02x}"))
            self.assertLess(C, 1e-3)

    def test_hex_round_trip_is_exact(self):
        # Every 5th value per channel: 52^3 = 140,608 colors.
        for r in range(0, 256, 5):
            for g in range(0, 256, 5):
                for b in range(0, 256, 5):
                    h = f"#{r:02x}{g:02x}{b:02x}"
                    self.assertEqual(v.oklab_to_hex(v.hex_to_oklab(h)), h)


class GamutMap(unittest.TestCase):
    def test_in_gamut_colors_pass_through(self):
        for h in ("#ff0000", "#00ff00", "#0000ff", "#808080", "#f0635a"):
            self.assertEqual(v.oklab_to_hex(v.hex_to_oklab(h)), h)

    def test_out_of_gamut_lands_in_gamut_keeping_lightness_and_hue(self):
        lab = v.oklch_to_oklab((0.7, 0.4, 150))  # far outside sRGB
        rgb = v.gamut_map(lab)
        self.assertTrue(all(0 <= c <= 1 for c in rgb))
        L, _, h = v.oklab_to_oklch(v._encoded_to_oklab(rgb))
        self.assertAlmostEqual(L, 0.7, delta=0.02)
        self.assertAlmostEqual(h, 150, delta=3)

    def test_extremes(self):
        self.assertEqual(v.oklab_to_hex((1.2, 0.1, 0.1)), "#ffffff")
        self.assertEqual(v.oklab_to_hex((-0.1, 0.0, 0.0)), "#000000")


class Contrast(unittest.TestCase):
    def test_wcag_bounds(self):
        self.assertAlmostEqual(v.contrast("#000000", "#ffffff"), 21.0, places=6)
        self.assertEqual(v.contrast("#777777", "#777777"), 1.0)

    def test_symmetric(self):
        self.assertEqual(v.contrast("#f0635a", "#232020"), v.contrast("#232020", "#f0635a"))


class Mix(unittest.TestCase):
    ENDS = [("#f0635a", "#ffb3a8"), ("#232020", "#51463e"), ("#6cc06c", "#257033"), ("#000000", "#ffffff")]

    def test_ends_are_the_given_colors(self):
        for a, b in self.ENDS:
            self.assertEqual((v.mix(a, b, 0), v.mix(a, b, 1)), (a, b))

    def test_lightness_is_monotonic(self):
        for a, b in self.ENDS:
            ls = [v.hex_to_oklab(v.mix(a, b, i / 255))[0] for i in range(256)]
            rising = ls[-1] >= ls[0]
            for x, y in zip(ls, ls[1:]):
                # 8-bit rounding may repeat a point; it may not reverse by more
                # than the rounding of one channel step.
                self.assertTrue((y >= x - 2e-3) if rising else (y <= x + 2e-3), (a, b, x, y))

    def test_rejects_t_outside_the_line(self):
        for t in (-0.1, 1.1):
            with self.assertRaises(ValueError):
                v.mix("#000000", "#ffffff", t)


class Scale(unittest.TestCase):
    YOGA = v.load(v.ROOT / "yoga" / "night.toml")["colors"]
    WHITE = v.load(v.ROOT / "white" / "day.toml")["colors"]

    def test_three_fixed_points(self):
        for c, pol in ((self.YOGA, "dark"), (self.WHITE, "light")):
            for name in v.SCALES:
                for steps in (5, 10):
                    s = v.scale(c, name, steps, polarity=pol)
                    self.assertEqual(len(s), 2 * steps + 1)
                    self.assertEqual(s[steps if name == "background" else 0], c["background"])
                    if name != "background":
                        self.assertEqual(s[steps], c[name])
                    self.assertEqual(s[-1], c[f"{name}-bright"])

    def test_default_is_ten(self):
        self.assertEqual(v.STEPS, 10)
        self.assertEqual(len(v.scale(self.YOGA, "danger")), 21)

    def test_role_scales_move_away_from_the_background(self):
        for c in (self.YOGA, self.WHITE):
            away = 1 if v.hex_to_oklab(c["foreground"])[0] > v.hex_to_oklab(c["background"])[0] else -1
            for name in v.ROLES:
                ls = [v.hex_to_oklab(h)[0] * away for h in v.scale(c, name)]
                for x, y in zip(ls, ls[1:]):
                    self.assertGreaterEqual(y, x - 2e-3, name)

    def test_background_scale_runs_up_to_its_bright_and_down_to_the_near_extreme(self):
        for c, pol, near in ((self.YOGA, "dark", "#000000"), (self.WHITE, "light", "#ffffff")):
            for steps in (5, 10):
                s = v.scale(c, "background", steps, polarity=pol)
                want = [
                    v.mix(c["background"], near, v.SUNKEN * -k / steps)
                    if k < 0
                    else v.mix(c["background"], c["background-bright"], k / steps)
                    for k in range(-steps, steps + 1)
                ]
                self.assertEqual(s, want)
                self.assertEqual(s[0], v.mix(c["background"], near, 0.5))

    def test_background_needs_the_declared_polarity_below_zero(self):
        with self.assertRaises(ValueError):
            v.level(self.YOGA, "background", -1)
        self.assertEqual(
            v.level(self.YOGA, "background", 2),
            v.mix(self.YOGA["background"], self.YOGA["background-bright"], 0.2),
        )

    def test_background_surfaces_keep_their_pre_v1_place(self):
        # base01 of the pre-v1 (vogix16) themes, the surface just above the background.
        for name, base01 in (("amber", "#2b1c02"), ("orange", "#33190a"), ("mainframe", "#2e1d00")):
            c = v.load(v.ROOT / name / "night.toml")["colors"]
            d = v.delta_eok(v.hex_to_oklab(v.level(c, "background", 2)), v.hex_to_oklab(base01))
            self.assertLess(d, 2 * v.JND, name)

    def test_background_scale_is_monotonic_and_its_surfaces_distinct(self):
        # Before rounding the 21 levels run monotonically in Oklab L; after it,
        # the surface levels -3 .. +10 are distinct hex, and a sunken level
        # -4 .. -10 repeats its neighbour only where the two are under one
        # 8-bit code apart.
        for d in v.theme_dirs():
            for variant in v.POLARITIES:
                t = v.load(d / f"{variant}.toml")
                c, pol = t["colors"], t["polarity"]
                bg = v.hex_to_oklab(c["background"])
                ends = (v.hex_to_oklab(v.NEAR_EXTREME[pol]), v.hex_to_oklab(c["background-bright"]))
                raw = []
                for j in range(-v.STEPS, v.STEPS + 1):
                    end, f = (ends[0], v.SUNKEN * -j / v.STEPS) if j < 0 else (ends[1], j / v.STEPS)
                    raw.append(tuple(p + (q - p) * f for p, q in zip(bg, end)))
                L = [x[0] for x in raw]
                rising = L[-1] > L[0]
                self.assertTrue(
                    all((b > a) == rising and b != a for a, b in zip(L, L[1:])), f"{d.name}/{variant}"
                )
                s = v.scale(c, "background", polarity=pol)
                surfaces = s[v.STEPS - 3 :]
                self.assertEqual(len(set(surfaces)), len(surfaces), f"{d.name}/{variant}")
                for k in range(0, 7):
                    if s[k] == s[k + 1]:
                        a, b = (v.oklab_to_linear_srgb(raw[i]) for i in (k, k + 1))
                        gap = max(abs(v.to_encoded(x) - v.to_encoded(y)) for x, y in zip(a, b))
                        self.assertLess(gap * 255, 1, f"{d.name}/{variant} level {k - v.STEPS}")

    def test_level_rejects_out_of_range(self):
        for j, steps in ((-11, 10), (11, 10), (0, 0)):
            with self.assertRaises(ValueError):
                v.level(self.YOGA, "danger", j, steps)

    def test_pulse_and_blink_are_seamless_loop_periods(self):
        c = self.YOGA
        p = v.pulse(c, "danger")
        self.assertEqual(len(p), 20)
        self.assertEqual((p[0], p[10], p[-1]), (c["danger"], c["danger-bright"], v.level(c, "danger", 1)))
        b = v.blink(c, "danger")
        self.assertEqual(len(b), 40)
        self.assertEqual((b[0], b[10], b[20]), (c["background"], c["danger"], c["danger-bright"]))
        self.assertEqual(b[-1], v.level(c, "danger", -9))

    def test_steps_sample_the_same_lines(self):
        c = self.YOGA
        self.assertEqual(v.scale(c, "danger", 5), v.scale(c, "danger", 10)[::2])


class DeriveBright(unittest.TestCase):
    def test_dark_moves_a_third_of_the_way_to_white_keeping_hue(self):
        normal = "#f0635a"
        bright = v.derive_bright(normal, "dark")
        Ln, _, hn = v.oklab_to_oklch(v.hex_to_oklab(normal))
        Lb, _, hb = v.oklab_to_oklch(v.hex_to_oklab(bright))
        self.assertAlmostEqual(Lb, Ln + (1 - Ln) / 3, delta=0.02)
        # Gamut mapping returns the clipped color once it is within one JND
        # (0.02 deltaEOK) of the target, and clipping may turn the hue a few
        # degrees at low chroma.
        self.assertAlmostEqual(hb, hn, delta=6)

    def test_light_gains_chroma_and_darkens_one_to_two_and_a_half_jnd(self):
        # A light palette's bright is more prominent through chroma, not
        # darkness: 0.02 .. 0.05 darker in Oklab L, two JND from its normal,
        # lower in luminance (so more contrast on the background), same hue.
        for normal in ("#b32a26", "#592d00", "#7b4400", "#1d4f86", "#3f6b3a", "#6a4c9c"):
            b = v.derive_bright(normal, "light")
            Ln, _, hn = v.oklab_to_oklch(v.hex_to_oklab(normal))
            Lb, _, hb = v.oklab_to_oklch(v.hex_to_oklab(b))
            self.assertLessEqual(Lb, Ln - 0.02 + 2e-3, normal)
            self.assertGreaterEqual(Lb, Ln - 0.05 - 2e-3, normal)
            self.assertGreaterEqual(
                v.delta_eok(v.hex_to_oklab(b), v.hex_to_oklab(normal)), v.DISTINCT, normal
            )
            self.assertLess(v.relative_luminance(b), v.relative_luminance(normal), normal)
            inside = all(0x10 <= int(normal[i : i + 2], 16) <= 0xEF for i in (1, 3, 5))
            if inside:  # on the sRGB edge, 8-bit rounding moves a dark color's hue
                self.assertLess(min(abs(hb - hn), 360 - abs(hb - hn)), 1.0, normal)

    def test_the_domain_themes_and_neon_exist(self):
        names = {d.name for d in v.theme_dirs()}
        self.assertLessEqual({"aware", "land", "sea", "air", "space", "cyber", "neon"}, names)

    # The domain themes are the Aether Defense Systems website's domain modes
    # (src/themes.css): its ground (--bg) and text (--fg); its accent (--acc),
    # which marks every focus and selection and its links, is `active`; its lit
    # color (--glow) is `highlight`; `link` is the accent moved only as far as
    # it must to stay two JND from `active`.
    WEBSITE = {
        # aware is the website's default mode (decisions/0279)
        ("aware", "night"): ("#101113", "#dde2e6", "#7abbe5", "#73f5fc"),
        ("aware", "day"): ("#dee1e4", "#181d24", "#00447d", "#33373c"),
        ("land", "night"): ("#121912", "#eae0cb", "#a0d3ac", "#fddb72"),
        ("sea", "night"): ("#101820", "#dae2eb", "#c5b28d", "#ffd98b"),
        ("air", "night"): ("#111726", "#dce2e9", "#90aeff", "#f1df88"),
        ("space", "night"): ("#17161c", "#e1e1e5", "#cab9f5", "#c1e4fb"),
        ("cyber", "night"): ("#051a21", "#d3e5ea", "#0acdd4", "#a7edec"),
        ("land", "day"): ("#f4e8d4", "#211c15", "#842715", "#163918"),
        ("sea", "day"): ("#e2ebf0", "#071b3d", "#354065", "#072077"),
        ("air", "day"): ("#dfeafb", "#111b37", "#1439b6", "#1b1f7a"),
        ("space", "day"): ("#e9e9ed", "#141d2d", "#553788", "#1c2e58"),
        ("cyber", "day"): ("#d3f0f3", "#051f33", "#02574a", "#002d69"),
    }

    def test_the_domain_themes_take_the_websites_colors(self):
        for (theme, variant), (bg, fg, acc, glow) in self.WEBSITE.items():
            c = v.load(v.ROOT / theme / f"{variant}.toml")["colors"]
            got = (c["background"], c["foreground"], c["active"], c["highlight"])
            self.assertEqual(got, (bg, fg, acc, glow), f"{theme}/{variant}")
            dE = v.delta_eok(v.hex_to_oklab(c["link"]), v.hex_to_oklab(acc))
            self.assertLessEqual(dE, 1.5 * v.DISTINCT, f"{theme}/{variant} link")

    def test_aware_takes_the_websites_subtle_text(self):
        # aware's comments and subtle text are the website's --dim, from its
        # default :root by night and its light tone by day (AWR5).
        for variant, dim in (("night", "#acb6bf"), ("day", "#3e4751")):
            c = v.load(v.ROOT / "aware" / f"{variant}.toml")["colors"]
            self.assertEqual(c["background-bright"], dim, f"MARK-AWR5 aware/{variant}")

    def test_warning_is_never_mistaken_for_danger(self):
        # In every theme warning and danger are at least 15 deg of hue apart,
        # the shorter way round, and two JND apart.
        for d in v.theme_dirs():
            for variant in v.POLARITIES:
                c = v.load(d / f"{variant}.toml")["colors"]
                w, x = (v.oklab_to_oklch(v.hex_to_oklab(c[r])) for r in ("warning", "danger"))
                gap = abs(w[2] - x[2]) % 360
                self.assertGreaterEqual(min(gap, 360 - gap), 15, f"{d.name}/{variant}")
                dE = v.delta_eok(v.hex_to_oklab(c["warning"]), v.hex_to_oklab(c["danger"]))
                self.assertGreaterEqual(dE, v.DISTINCT, f"{d.name}/{variant}")

    def test_day_brights_follow_the_light_rule_and_warm_colors_stay_off_brown(self):
        for d in v.theme_dirs():
            c = v.load(d / "day.toml")["colors"]
            for name in v.SCALES[1:]:
                n, b = c[name], c[f"{name}-bright"]
                self.assertTrue(v.more_prominent(b, n, c["background"], "light"), f"{d.name} {name}")
                self.assertGreaterEqual(
                    v.hex_to_oklab(b)[0], v.hex_to_oklab(n)[0] - 0.05 - 2e-3, f"{d.name} {name}"
                )
                for h in (n, b) if name != "foreground" else ():  # the floor binds the six roles, not text
                    L, C, hue = v.oklab_to_oklch(v.hex_to_oklab(h))
                    if 35 <= hue <= 110 and C >= 0.05:
                        self.assertGreaterEqual(L, v.WARM_FLOOR, f"{d.name} {name} {h}")

    def test_bright_has_more_contrast_than_normal(self):
        for normal, bg, pol in (("#f0635a", "#232020", "dark"), ("#b32a26", "#ebecf0", "light")):
            self.assertGreater(v.contrast(v.derive_bright(normal, pol), bg), v.contrast(normal, bg))


class Import(unittest.TestCase):
    # tinted-theming's own example palette from base16 styling.md
    # (`[[source: base16-styling]]`, the table's swatches).
    BASE16 = {
        "base00": "#282c34", "base01": "#3f4451", "base02": "#4f5666", "base03": "#545862",
        "base04": "#9196a1", "base05": "#abb2bf", "base06": "#e6e6e6", "base07": "#ffffff",
        "base08": "#e06c75", "base09": "#d19a66", "base0A": "#e5c07b", "base0B": "#98c379",
        "base0C": "#56b6c2", "base0D": "#61afef", "base0E": "#c678dd", "base0F": "#be5046",
    }  # fmt: skip

    def test_base16_uses_ansi_positions(self):
        out, _ = v.import_base16(self.BASE16)
        self.assertEqual(out["background"], "#282c34")
        self.assertEqual(out["background-bright"], "#545862")
        self.assertEqual(out["foreground"], "#abb2bf")
        self.assertEqual(out["foreground-bright"], "#ffffff")
        self.assertEqual(len(out), 16)

    def test_base16_color_sits_at_its_level(self):
        out, levels = v.import_base16(self.BASE16)
        for role, k in levels.items():
            given = self.BASE16[v.ANSI_FROM_BASE16[v.SLOTS.index(role)]]
            at_k = v.level(out, role, k)
            self.assertLess(v.delta_eok(v.hex_to_oklab(at_k), v.hex_to_oklab(given)), v.JND, role)

    def test_base16_level_comes_from_the_greys(self):
        # Lightness along base00 -> base07 gives the level: a color as light as
        # base07 is the bright end, +10.
        _, levels = v.import_base16(dict(self.BASE16, base08="#ffffff"))
        self.assertEqual(levels["danger"], 10)
        # A color as dark as base00 can only be the normal itself, level 0.
        _, levels = v.import_base16(dict(self.BASE16, base08="#3a2b2d"))
        self.assertEqual(levels["danger"], 0)

    def test_base16_normal_stays_legible(self):
        # The guard: whatever the placement, a normal passes 4.5:1 unless the
        # given color is the normal itself (level 0).
        out, levels = v.import_base16(self.BASE16)
        for role, j in levels.items():
            if j > 0:
                self.assertGreaterEqual(v.contrast(out[role], out["background"]), 4.5, role)

    def test_base16_places_mid_scale(self):
        _, levels = v.import_base16(self.BASE16)
        self.assertTrue(any(0 < j < 10 for j in levels.values()), levels)

    def test_light_placement_is_independent_of_the_solve_step_count(self):
        n = v.PLACEMENT_SOLVE
        sweep = [
            f"#{r:02x}{g:02x}{b:02x}"
            for r in range(0, 256, 85)
            for g in range(0, 256, 85)
            for b in range(0, 256, 85)
        ]
        for h in [*sweep, "#142d2b", "#ca1243", "#d75f00", "#383a42"]:
            for t in (0.1, 0.5, 0.9, 1.0):
                self.assertEqual(
                    v.ends_through(h, t, "light", n), v.ends_through(h, t, "light", 2 * n), f"{h} t={t}"
                )

    def test_ends_through_generalises_derive_bright(self):
        for h, pol in (("#e06c75", "dark"), ("#b32a26", "light")):
            self.assertEqual(v.ends_through(h, 0, pol), (h, v.derive_bright(h, pol)))
            self.assertEqual(v.ends_through(h, 1, pol)[1], h)

    def test_base16_import_is_independent_of_render_steps(self):
        before = v.import_base16(self.BASE16)
        saved, v.STEPS = v.STEPS, 5
        try:
            self.assertEqual(v.import_base16(self.BASE16), before)
        finally:
            v.STEPS = saved

    def test_base16_light_palette(self):
        light = {
            "base00": "#fafafa", "base01": "#f0f0f1", "base02": "#e5e5e6", "base03": "#a0a1a7",
            "base04": "#696c77", "base05": "#383a42", "base06": "#202227", "base07": "#090a0b",
            "base08": "#ca1243", "base09": "#d75f00", "base0A": "#c18401", "base0B": "#50a14f",
            "base0C": "#0184bc", "base0D": "#4078f2", "base0E": "#a626a4", "base0F": "#986801",
        }  # fmt: skip
        out, levels = v.import_base16(light)
        self.assertEqual(v.polarity_of(out["background"], out["foreground"]), "light")
        for role, j in levels.items():
            # A light palette's bright is darker than its normal.
            self.assertLess(v.hex_to_oklab(out[f"{role}-bright"])[0], v.hex_to_oklab(out[role])[0], role)
            if j > 0:
                self.assertGreaterEqual(v.contrast(out[role], out["background"]), 4.5, role)

    def test_base16_empty_grey_span_places_everything_at_zero(self):
        flat = dict(self.BASE16, base07=self.BASE16["base00"])
        _, levels = v.import_base16(flat)
        self.assertEqual(set(levels.values()), {0})

    def test_base16_accepts_bare_uppercase_hex(self):
        bare = {k: x.lstrip("#").upper() for k, x in self.BASE16.items()}
        self.assertEqual(v.import_base16(bare), v.import_base16(self.BASE16))

    def test_base24_and_ansi16_derive_nothing(self):
        b24 = dict(self.BASE16, base10="#21252b", base11="#181a1f", base12="#ff7b86", base13="#efb074",
                   base14="#b1e18b", base15="#63d4e0", base16="#67cdff", base17="#e48bff")  # fmt: skip
        out = v.import_base24(b24)
        self.assertEqual(out["danger-bright"], "#ff7b86")
        self.assertEqual(out["active-bright"], "#63d4e0")
        ansi = {f"color{i:02d}": out[s] for i, s in enumerate(v.SLOTS)}
        self.assertEqual(v.import_ansi16(ansi), out)


class Correction(unittest.TestCase):
    YOGA = v.load(v.ROOT / "yoga" / "night.toml")["colors"]

    def test_correct_reaches_the_bar_minimally(self):
        for bg, pol, colors in (
            ("#232020", "dark", ("#51463e", "#3a2927", "#f0635a")),
            ("#ebecf0", "light", ("#8d8f99", "#c2c3ca", "#b32a26")),
        ):
            for color in colors:
                for b in (3.0, 4.5):
                    out = v.correct(color, bg, b, pol)
                    self.assertGreaterEqual(v.contrast(out, bg), b)
                    if v.contrast(color, bg) >= b:
                        self.assertEqual(out, color)
                    else:
                        self.assertLess(v.contrast(out, bg), b + 0.1)

    def test_correct_moves_in_the_palettes_direction(self):
        # A mid-grey background: the direction comes from the palette, not
        # from the background's lightness alone.
        self.assertGreater(v.hex_to_oklab(v.correct("#707070", "#646464", 4.5, "dark"))[0], 0.6)
        self.assertLess(v.hex_to_oklab(v.correct("#5a5a5a", "#646464", 4.5, "light"))[0], 0.4)

    def test_unreachable_bar_leaves_a_shortfall(self):
        out = v.correct("#707070", "#8a8a8a", 7.0, "dark")
        self.assertEqual(out, "#ffffff")
        self.assertLess(v.contrast(out, "#8a8a8a"), 7.0)

    def test_correct_keeps_hue(self):
        out = v.correct("#6a3a36", "#232020", 4.5, "dark")
        h0 = v.oklab_to_oklch(v.hex_to_oklab("#6a3a36"))[2]
        h1 = v.oklab_to_oklch(v.hex_to_oklab(out))[2]
        self.assertAlmostEqual(h0, h1, delta=6)

    def test_shortfalls_reports_each_slot_below_its_bar(self):
        c = dict(self.YOGA, danger="#4a2a28", **{"background-bright": "#51463e"})  # 1.77:1
        found = {s for s, _, _ in v.shortfalls(c)}
        self.assertIn("danger", found)
        self.assertIn("background-bright", found)
        self.assertNotIn("background", found)

    def test_bars(self):
        self.assertIsNone(v.bar("background"))
        self.assertEqual(v.bar("background-bright"), 3.0)
        self.assertEqual({v.bar(s) for s in v.SLOTS[1:] if s != "background-bright"}, {4.5})

    def test_correct_palette_rederives_a_bright_that_is_not_more_prominent(self):
        c = dict(self.YOGA, **{"danger-bright": "#d45b53"})  # dimmer than danger
        fixed, changes = v.correct_palette(c)
        self.assertEqual(fixed["danger-bright"], v.derive_bright(fixed["danger"], "dark"))
        self.assertIn("danger-bright", {s for s, _, _ in changes})

    def test_correct_palette_leaves_no_shortfall_and_never_touches_background(self):
        for d in v.theme_dirs():
            for variant in v.POLARITIES:
                c = v.load(d / f"{variant}.toml")["colors"]
                fixed, changes = v.correct_palette(c)
                self.assertEqual(v.shortfalls(fixed), [], d.name)
                self.assertEqual(fixed["background"], c["background"])
                self.assertTrue(all(s != "background" for s, _, _ in changes))

    def test_correct_palette_is_idempotent_and_normalizes(self):
        upper = {s: x.upper() for s, x in self.YOGA.items()}
        once, _ = v.correct_palette(upper)
        self.assertEqual(v.correct_palette(once), (once, []))
        self.assertNotIn("background", {s for s, _, _ in v.correct_palette(upper)[1]})


class Polarity(unittest.TestCase):
    def test_polarity_of(self):
        self.assertEqual(v.polarity_of("#232020", "#a89c90"), "dark")
        self.assertEqual(v.polarity_of("#ebecf0", "#47484f"), "light")
        self.assertEqual(v.polarity_of("#8a8a8a", "#f0f0f0"), "dark")

    def test_invalid_polarity_and_hex_are_rejected(self):
        with self.assertRaises(ValueError):
            v.derive_bright("#f0635a", "Dark")
        for bad in ("##ffffff", "+f+f+f", "#fff", "ggg000"):
            with self.assertRaises(ValueError):
                v.hex_to_srgb(bad)


class Distinct(unittest.TestCase):
    def test_flags_a_role_equal_to_foreground(self):
        c = dict(v.load(v.ROOT / "yoga" / "night.toml")["colors"], success="#a89c90")
        self.assertIn(("success", "foreground", 0.0), v.too_close(c))

    def test_distinct_palette_has_no_warning(self):
        self.assertEqual(v.too_close(v.load(v.ROOT / "yoga" / "night.toml")["colors"]), [])


class Names(unittest.TestCase):
    YOGA = v.load(v.ROOT / "yoga" / "night.toml")["colors"]

    def test_slots_and_levels_resolve(self):
        c = self.YOGA
        self.assertEqual(v.resolve(c, "danger"), c["danger"])
        self.assertEqual(v.resolve(c, "danger-bright"), c["danger-bright"])
        self.assertEqual(v.resolve(c, "danger[0]"), c["danger"])
        self.assertEqual(v.resolve(c, "danger[+10]"), c["danger-bright"])
        self.assertEqual(v.resolve(c, "danger[-10]"), c["background"])
        self.assertEqual(v.resolve(c, "danger[-8]"), v.level(c, "danger", -8))
        self.assertEqual(v.resolve(c, "link[+3]", 5), v.level(c, "link", 3, 5))

    def test_malformed_names_are_rejected(self):
        for bad in (
            "danger[8]",
            "danger[+0]",
            "danger[-08]",
            "danger-bright[+1]",
            "notice",
            "danger[]",
            "Danger",
        ):
            with self.assertRaises(ValueError, msg=bad):
                v.resolve(self.YOGA, bad)


class Slots(unittest.TestCase):
    def test_ansi_order(self):
        self.assertEqual(len(v.SLOTS), 16)
        self.assertEqual(v.SLOTS[0], "background")
        self.assertEqual(v.SLOTS[1], "danger")
        self.assertEqual(v.SLOTS[7], "foreground")
        self.assertEqual(v.SLOTS[8], "background-bright")
        self.assertEqual(v.SLOTS[15], "foreground-bright")


class Release(unittest.TestCase):
    """Releases are tagged locally and pushed; no GitHub Actions."""

    SEMVER = r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$"

    def test_version_is_semver(self):
        self.assertRegex(v.VERSION, self.SEMVER)

    def test_spec_states_the_version(self):
        spec = (v.ROOT / "docs" / "design-system.md").read_text()
        self.assertIn(f"Version: **{v.VERSION}**.", spec)

    def test_changelog_has_the_version(self):
        changelog = (v.ROOT / "CHANGELOG.md").read_text()
        self.assertIn(f"## {v.VERSION}", changelog)

    def test_no_github_actions_or_release_bot(self):
        self.assertFalse((v.ROOT / ".github" / "workflows").exists())
        for name in ("release-please-config.json", ".release-please-manifest.json"):
            self.assertFalse((v.ROOT / name).exists(), name)


class SpecExample(unittest.TestCase):
    def test_theme_file_example_is_yoga_night(self):
        spec = (v.ROOT / "docs" / "design-system.md").read_text()
        block = spec.split("```toml\n", 1)[1].split("```", 1)[0]
        stated = dict(re.findall(r'^([a-z-]+)\s*=\s*"(#[0-9a-f]{6})"', block, re.M))
        self.assertEqual(stated, v.load(v.ROOT / "yoga" / "night.toml")["colors"])


if __name__ == "__main__":
    unittest.main()
