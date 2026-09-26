"""Properties of the reference. Everything the spec states rests on these."""

import unittest

import vogix2 as v

# Ottosson's "Table of example XYZ and Oklab pairs", rounded to three decimals
# by the source itself. `[[source: ottosson-oklab]]`
OTTOSSON_XYZ_OKLAB = [
    ((0.950, 1.000, 1.089), (1.000, 0.000, 0.000)),
    ((1.000, 0.000, 0.000), (0.450, 1.236, -0.019)),
    ((0.000, 1.000, 0.000), (0.922, -0.671, 0.263)),
    ((0.000, 0.000, 1.000), (0.153, -1.415, -0.449)),
]

# M1 of the same post (XYZ -> LMS). The reference converts from linear sRGB,
# whose matrix is M1 composed with sRGB -> XYZ; the table is in XYZ, so the
# test goes through M1 and the reference's M2 and cube root.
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


class Scale(unittest.TestCase):
    ENDS = [("#f0635a", "#ffb3a8"), ("#232020", "#51463e"), ("#6cc06c", "#257033"), ("#000000", "#ffffff")]

    def test_ends_are_the_given_colors(self):
        for n in (2, 3, 8, 16, 24, 256):
            for a, b in self.ENDS:
                s = v.scale(a, b, n)
                self.assertEqual(len(s), n)
                self.assertEqual((s[0], s[-1]), (a, b))

    def test_lightness_is_monotonic(self):
        for n in (8, 16, 256):
            for a, b in self.ENDS:
                ls = [v.hex_to_oklab(h)[0] for h in v.scale(a, b, n)]
                rising = ls[-1] >= ls[0]
                for x, y in zip(ls, ls[1:]):
                    # 8-bit rounding may repeat a level; it may not reverse by
                    # more than the rounding of one channel step.
                    self.assertTrue((y >= x - 2e-3) if rising else (y <= x + 2e-3), (a, b, n, x, y))

    def test_coarser_scale_is_a_sample_of_a_finer_one(self):
        # Level k of 8 sits where level 1 + (k-1)*(n-1)/7 of n sits, when that
        # is an integer: the scale is one line, sampled.
        a, b = self.ENDS[0]
        s8, s15 = v.scale(a, b, 8), v.scale(a, b, 15)
        self.assertEqual(s8, s15[::2])

    def test_place_finds_a_level_on_its_own_scale(self):
        a, b = self.ENDS[0]
        for n in (8, 16):
            for k, h in enumerate(v.scale(a, b, n), start=1):
                got, de = v.place(h, a, b, n)
                self.assertEqual(got, k)
                self.assertLess(de, 1e-9)

    def test_level_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            v.level("#000000", "#ffffff", 0, 8)
        with self.assertRaises(ValueError):
            v.level("#000000", "#ffffff", 9, 8)
        with self.assertRaises(ValueError):
            v.level("#000000", "#ffffff", 1, 1)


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

    def test_light_moves_a_third_of_the_way_to_black(self):
        normal = "#b32a26"
        Ln = v.hex_to_oklab(normal)[0]
        Lb = v.hex_to_oklab(v.derive_bright(normal, "light"))[0]
        self.assertAlmostEqual(Lb, Ln * 2 / 3, delta=0.02)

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
            at_k = v.level(out[role], out[f"{role}-bright"], k, 8)
            self.assertLess(v.delta_eok(v.hex_to_oklab(at_k), v.hex_to_oklab(given)), v.JND, role)

    def test_base16_level_comes_from_the_palette(self):
        # Darker than this dark theme's foreground: the normal end, level 1.
        _, levels = v.import_base16(self.BASE16)
        self.assertEqual(levels["danger"], 1)
        # As light as its foreground-bright: the bright end, level 8.
        _, levels = v.import_base16(dict(self.BASE16, base08="#ffffff"))
        self.assertEqual(levels["danger"], 8)
        # Halfway along base05 -> base07 in lightness: a middle level.
        mid = v.oklab_to_hex(v.oklch_to_oklab((
            (v.hex_to_oklab("#abb2bf")[0] + v.hex_to_oklab("#ffffff")[0]) / 2,
            0.08, 20)))  # fmt: skip
        _, levels = v.import_base16(dict(self.BASE16, base08=mid))
        self.assertIn(levels["danger"], (4, 5))

    def test_ends_through_generalises_derive_bright(self):
        for h, pol in (("#e06c75", "dark"), ("#b32a26", "light")):
            self.assertEqual(v.ends_through(h, 1, 8, pol), (h, v.derive_bright(h, pol)))
            normal, bright = v.ends_through(h, 8, 8, pol)
            self.assertEqual(bright, h)

    def test_base24_and_ansi16_derive_nothing(self):
        b24 = dict(self.BASE16, base10="#21252b", base11="#181a1f", base12="#ff7b86", base13="#efb074",
                   base14="#b1e18b", base15="#63d4e0", base16="#67cdff", base17="#e48bff")  # fmt: skip
        out = v.import_base24(b24)
        self.assertEqual(out["danger-bright"], "#ff7b86")
        self.assertEqual(out["active-bright"], "#63d4e0")
        ansi = {f"color{i:02d}": out[s] for i, s in enumerate(v.SLOTS)}
        self.assertEqual(v.import_ansi16(ansi), out)


class Slots(unittest.TestCase):
    def test_ansi_order(self):
        self.assertEqual(len(v.SLOTS), 16)
        self.assertEqual(v.SLOTS[0], "background")
        self.assertEqual(v.SLOTS[1], "danger")
        self.assertEqual(v.SLOTS[7], "foreground")
        self.assertEqual(v.SLOTS[8], "background-bright")
        self.assertEqual(v.SLOTS[15], "foreground-bright")


if __name__ == "__main__":
    unittest.main()
