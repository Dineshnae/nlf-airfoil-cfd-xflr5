"""The results in README.md against the data files, and the points against the raw files. Needs nothing but Python."""
import csv
import json
import math
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TEXT = (ROOT / "README.md").read_text(encoding="utf-8")
RES = json.loads((DATA / "results.json").read_text())
WING = json.loads((DATA / "wing.json").read_text())
SAME = [("63-212", "2412"), ("63-215", "2415")]
FOUR = ("2412", "63-212", "2415", "63-215")
SMOOTH = {(r["section"], r["re"]): r for r in RES["second_reading"]["sections"] if r["surface"] == "smooth"}
ROUGH = [r for r in RES["second_reading"]["sections"] if r["surface"] == "rough"]


def rows(name):
    return list(csv.DictReader((DATA / name).read_text(encoding="ascii").splitlines()))


def lines(name):
    return len((DATA / name).read_text(encoding="ascii").splitlines()) - 1


def row(section, re_, state="clean"):
    return next(r for r in RES["table"] if (r["section"], r["re"], r["state"]) == (section, re_, state))


def at_03(re_, state="clean"):
    """Calculated difference in drag at a lift of 0.3 for both pairs."""
    return [next(r for r in RES["pairs"] if (r["laminar"], r["conventional"], r["re"], r["state"]) == (*p, re_, state))["cd_change"]["0.3"] for p in SAME]


def measured(re_, surface="smooth"):
    return [next(r for r in RES["second_reading"]["pairs"] if (r["laminar"], r["re"], r["surface"]) == (p[0], re_, surface))["tunnel"]["0.3"] for p in SAME]


def whole(x):
    return int(abs(x) + 0.5)


def sign(x):
    return ("+" if x > 0 else "−") * (whole(x) > 0) + f"{whole(x)} %"


def span(values):
    values = sorted(set(values))
    return f"{values[0]} to {values[-1]}" if len(values) > 1 else str(values[0])


def table(title):
    """Rows of the first table after a line of text, the heading first."""
    body = ("|" + TEXT.split(title, 1)[1].split("\n|", 1)[1]).split("\n\n", 1)[0].splitlines()
    return [[c.strip().strip("*") for c in r.strip("|").split("|")] for r in body[:1] + body[2:]]


class Readme(unittest.TestCase):
    def says(self, sentence):
        self.assertIn(sentence, TEXT)

    def test_answer(self):
        six, m, rough = at_03(6), measured(6), at_03(6, "tripped") + measured(6, "rough")
        self.assertLess(max(six + m + rough), 0)
        self.says(f"XFOIL gives a 63-series section {span(whole(x) for x in six)} % less drag than a four-digit section of the same thickness. The NACA wind tunnel measured {whole(m[0])} % less for 12 % thickness and {whole(m[1])} % less for 15 %")
        self.says(f"only {span(whole(x) for x in rough)} % less drag is left"), self.says("the 63-series section then has about a fifth less drag"), self.assertTrue(all(17.5 < abs(x) < 30 for x in six + m))
        self.says("**Reynolds 1 million, lift coefficient 0.3:** XFOIL shows no clear gain, {} and {}.".format(*map(sign, at_03(1))))
        flat, a, b = [r["tunnel"] for r in RES["similar_pairs"] if r["re"] == 1]
        self.assertLess(abs(flat), 2), self.assertLess(max(a, b), 0), self.says(f"no gain for the pair without camber, {whole(a)} and {whole(b)} % less drag for the two pairs with camber")
        met = [all(c["met"] for c in RES["checks"] if c["no"] == n) for n in range(1, 7)]
        self.assertEqual(met, [True, True, True, False, True, True]), self.says("five of the six limits set before the runs were met")
        self.says("% too low, the limit was {}.".format(next(c["limit"] for c in RES["checks"] if c["no"] == 4).removesuffix(" each")))

    def test_saving_table(self):
        want = [["Reynolds number", "12 % thick, XFOIL", "12 % thick, measured", "15 % thick, XFOIL", "15 % thick, measured"]] + [[title, sign(x[0]), m[0], sign(x[1]), m[1]] for title, x, m in (
            ("1 million", at_03(1), ["not measured"] * 2), ("3 million", at_03(3), [sign(y) for y in measured(3)]), ("6 million", at_03(6), [sign(y) for y in measured(6)]),
            ("9 million", at_03(9), [sign(y) for y in measured(9)]), ("6 million, rough nose", at_03(6, "tripped"), [sign(y) for y in measured(6, "rough")]))]
        self.assertEqual(table("Drag of the 63-series section against the four-digit section at a lift coefficient of 0.3:"), want)

    def test_similar_pairs(self):
        q, cd = RES["similar_pairs"], {(r["section"], float(r["re_million"])): float(r["cd"]) for r in rows("compare/similar_sections.csv")}
        for r in q:
            self.assertAlmostEqual(100 * (cd[r["laminar"], r["re"]] / cd[r["conventional"], r["re"]] - 1), r["tunnel"], 3)
        want = [["Reynolds number", "64(1)-012 against 0012", "64(1)-412 against 4412", "63(2)-415 against 4415"]]
        want += [[f"{n:g} million"] + [f"{sign(r['tunnel'])} / {sign(r['xfoil'])}".replace(" %", "") for lam in ("64-012", "64-412", "63-415") for r in q if (r["laminar"], r["re"]) == (lam, n)] for n in sorted({r["re"] for r in q})]
        self.assertEqual(table("Drag of the laminar section against the four-digit section in %, measured / XFOIL:"), want)
        gap = math.ceil(max(abs(r["xfoil"] - r["tunnel"]) for r in q))
        self.says(f"XFOIL agrees with these tests to within {gap} points"), self.says(f"XFOIL is within {gap} points of the measured difference in all {len(q)} comparisons, with Ncrit 9 and the design lift from theory")
        top, bottom = zip(*(row(s, 1)["transition_at_03"] for s in ("2412", "63-212")))
        self.says("In XFOIL the 12 % pair of this study behaves like the first pair, the one without camber"), self.says("(to {:.0f} % of the chord on top and {:.0f} % below, against {:.0f} and {:.0f} %)".format(100 * top[0], 100 * bottom[0], 100 * top[1], 100 * bottom[1]))

    def test_choices_in_the_similar_pairs(self):
        """How far the agreement depends on Ncrit and on the lift, and where the 12 % pair of the study stands."""
        c, q = RES["similar_choices"], {(r["laminar"], r["re"]): whole(r["tunnel"]) for r in RES["similar_pairs"]}
        alone, both = ({k: v for k, v in c.items() if ("," in k) == two} for two in (False, True))      # one choice changed, or lift and Ncrit together
        self.assertEqual(set(alone), {"lift 0.4", "lift 0.6", "lowest drag", "Ncrit 11"}), self.assertEqual(set(both), {f"{k}, Ncrit 11" for k in alone if k != "Ncrit 11"})
        gap, quiet = math.ceil(max(abs(r["xfoil"] - r["tunnel"]) for r in RES["similar_pairs"])), whole(c["Ncrit 11"]["largest_gap"])
        lift = sorted(whole(c[k]["largest_gap"]) for k in ("lift 0.4", "lift 0.6", "lowest drag"))
        self.assertLess(lift[-1], quiet), self.assertLess(max(v["at_re"] for v in c.values()), 6)
        self.says(f"with another lift or with quieter air (Ncrit 11 instead of 9) the gap is up to {quiet} points"), self.says(f"With another lift or with Ncrit 11 the largest gap is {lift[0]} to {quiet} points, always below Reynolds 6 million")
        self.says(f"With a lift of 0.4 or 0.6 for the 4412 and 4415, or with the lowest drag of each section, the largest gap between XFOIL and NACA is {lift[0]} to {lift[-1]} points instead of {gap}. With Ncrit 11 instead of 9 it is {quiet} points.")
        worst, six = (span(whole(v[k]) for v in both.values()) for k in ("largest_gap", "largest_gap_from_6_million"))
        self.says(f"At 6 and 9 million the gap stays within {math.ceil(max(v['largest_gap_from_6_million'] for v in alone.values()))} points in all these cases. With lift and Ncrit both changed it is {worst} points, and {six} points at 6 and 9 million.")
        plan, added = (ROOT / "PLAN.md").read_text(encoding="utf-8").split("## Changes after the first run")
        self.assertIn("free transition, Ncrit 9.", plan), self.says("10 to 12 for a clean one. The plan fixed 9, the standard value, before the runs.")
        self.assertIn(f"The largest gap to NACA is then {worst} points, and {six} points at 6 and 9 million.", added)
        one = RES["similar_single_sections"]
        self.assertEqual(one["values"], 42), self.assertLess(one["highest"], 0), self.says(f"The drag itself comes out {whole(one['highest'])} to {whole(one['lowest'])} % too low for all six sections")
        self.assertEqual(q["64-412", 3], q["64-412", 6])
        self.says(f"In the tunnel the 12 % pair is closer to the second pair: {whole(measured(3)[0])} and {whole(measured(6)[0])} % less drag at 3 and 6 million, against {q['64-012', 3]} and {q['64-012', 6]} % for the first pair and {q['64-412', 3]} % for the second. So a gain at 1 million and lift 0.3 is possible, although XFOIL shows none there."), self.assertGreater(at_03(1)[0], 0)
        cd = {(r["section"], r["re_million"]): float(r["cd"]) for r in rows("compare/similar_sections.csv")}
        fourth, third = ([100 * (cd[s, n] / cd["4415", n] - 1) for n in ("0.7", "1", "1.5", "2", "3", "6", "9")] for s in ("64-415", "63-415"))
        self.assertTrue(all(a > b for a, b in zip(fourth[:3], third[:3])) and all(abs(a - b) < 3.5 for a, b in zip(fourth[3:], third[3:])) and fourth[1] < 0 < fourth[0])
        self.says(f"With the 64(2)-415 against the 4415 the gain at low Reynolds numbers is smaller than with the 63(2)-415: {whole(fourth[0])} % more drag at 0.7 million and {whole(fourth[1])} % less at 1 million. From 2 million on both gain about the same.")

    def test_lift_to_drag(self):
        want = [["Reynolds number"] + [f"NACA {c}" for c in FOUR]] + [[f"{n} million, {word}"] + [str(SMOOTH[c, n][key]) for c in FOUR] for n in (3, 6, 9) for word, key in (("measured", "best_ld_tunnel"), ("XFOIL", "best_ld_xfoil"))]
        self.assertEqual(table("Best lift-to-drag ratio of the section, smooth surface:"), want)
        t = {k: r["best_ld_tunnel"] for k, r in SMOOTH.items()}
        spread = max(max(t[c, n] for c in FOUR) / min(t[c, n] for c in FOUR) for n in (6, 9))
        self.says(f"all four sections lie within {math.ceil(100 * (spread - 1))} % of each other at Reynolds 6 and 9 million")
        a, b = (100 * (t[p[0], 3] / t[p[1], 3] - 1) for p in SAME)
        self.assertTrue(b < 0 < a), self.says(f"at 3 million the laminar section is {whole(a)} % better at 12 % thickness and {whole(b)} % worse at 15 %"), self.says(f"At 3 million the NACA 63-212 is {whole(a)} % better than the 2412, and the 63-215 is {whole(b)} % worse than the 2415")
        high = {s: [x for n in (3, 6, 9) for x in SMOOTH[s, n]["at_high_lift"]] for s in FOUR}
        self.assertLess(max(high["2412"] + high["2415"]), 0)
        self.says(f"There, at lift 0.6 to 1.1, XFOIL gives the four-digit sections {span(whole(x) for x in high['2412'] + high['2415'])} % too little drag, the laminar ones at most {whole(min(high['63-212'] + high['63-215']))} %.")

    def test_best_ratio_lies_above_the_low_drag_range(self):
        for s in ("63-212", "63-215"):
            for n in (3, 6):
                r = row(s, n)
                self.assertGreater(r["best_ld_cd"], 1.15 * r["cdmin"])

    def test_checks(self):
        shown_rows = table("the last three compare with the wind tunnel.")[1:]
        self.assertEqual(len(shown_rows), 6)
        for no, r in enumerate(shown_rows, 1):
            mine = [c for c in RES["checks"] if c["no"] == no]
            met = [c["met"] for c in mine]
            self.assertEqual(r[3], "met" if all(met) else "missed" if not any(met) else "partly missed", (no, met))
            self.assertEqual({r[2]}, {re.match(r"\d+ (%|points)", c["limit"]).group(0) for c in mine})          # the limit itself
            shown = [float(x) for x in re.findall(r"([-+]?\d+(?:\.\d+)?) %", r[1].replace("−", "-"))]           # with the sign
            stored = [float(x) for c in mine for x in re.findall(r"([-+]?\d+(?:\.\d+)?) %", c["value"])]
            size = [abs(x) for x in stored]
            self.assertTrue(shown)
            if no == 3:
                self.assertEqual(shown, [math.ceil(10 * max(size)) / 10])
            elif no == 4:
                self.assertEqual(shown, [max(size)]), self.assertLess(max(stored), 0), self.assertEqual(TEXT.count(f"{min(size):.0f} to {max(size):.0f} % too low"), 2)
            else:
                self.assertEqual(shown, stored)

    def test_remarks_on_the_checks(self):
        marks = next(c for c in RES["checks"] if "with_the_markers_of_the_plot" in c)["with_the_markers_of_the_plot"]
        self.assertLess(max(marks), 0), self.assertGreater(max(map(abs, marks)), 15), self.says(f"the fourth limit is missed as well: {span(whole(x) for x in marks)} % too low at lift 0 to 0.7")
        m = {(r["section"], r["re"]): r for r in RES["max_lift"]}["2415", 3]
        self.assertAlmostEqual(100 * (m["xfoil"] / m["tunnel"] - 1), m["difference"], 1), self.says(f"There XFOIL gives {whole(m['difference'])} % too much maximum lift at Reynolds 3 million")

    def test_second_reading(self):
        q = RES["second_reading"]
        self.assertEqual(q["points"], lines("compare/tunnel_all.csv")), self.says(f"[{q['points']} points read from NACA's plots]"), self.says(f"{q['points']} points for all four sections")
        self.assertEqual(len(q["pairs"]), 8), self.says(f"at lift 0.3 agrees with the tunnel to within {math.ceil(max(abs(r['tunnel']['0.3'] - r['xfoil']['0.3']) for r in q['pairs']))} points")
        self.says(f"to within {math.ceil(max(abs(r['tunnel']['0.3'] - r['xfoil']['0.3']) for r in q['pairs']))} percentage points in all eight comparisons")
        for lam, text in (("63-212", "For 12 % thickness this holds up to lift {}"), ("63-215", "for 15 % up to {}")):
            off = {x: max(abs(r["tunnel"][x] - r["xfoil"][x]) for r in q["pairs"] if r["laminar"] == lam) for x in q["pairs"][0]["tunnel"]}
            self.says(text.format(f"{float(min(x for x in off if off[x] > 8)) - 0.1:.1f}"))
        band = {s: [x for n in (3, 6, 9) for x in SMOOTH[s, n]["at_cruise_lift"]] for s in FOUR}
        three = [x for s in band if s != "63-212" for x in band[s]]
        self.assertLess(max(three), 0), self.says(f"At lift 0 to 0.45 XFOIL is {span([whole(max(three)), whole(min(three))])} % too low for three sections")
        self.says(f"it lies between {whole(min(band['63-212']))} % too low and {whole(max(band['63-212']))} % too high"), self.assertGreater(max(band["63-212"]), 0)
        low, high = [x for r in ROUGH for x in (r["drag_difference_from"], r["drag_difference_to"])], [x for r in ROUGH for x in r["at_high_lift"]]
        self.assertLess(max(low + high), 0), self.says(f"There XFOIL is {span([whole(max(low)), whole(min(low))])} % too low at lift 0 to 0.7, and up to {whole(min(high))} % above that.")

    def test_fixed_transition_and_flight(self):
        for name, text in (("fixed_transition", "With transition fixed at 5 % XFOIL is {c} to {a} % too low at lift 0.15 to 0.7."),
                           ("flight_clean", "On the same wing in flight with free transition XFOIL is {m} % too low on average; single points lie between {a} % too low and {b} % too high.")):
            d = [r["difference"] for r in RES[name]]
            self.assertEqual(len(d), sum(0.15 <= float(r["cl"]) < 0.7 for r in rows(f"compare/{name}.csv")))
            self.assertLess(min(d), 0), self.assertEqual(max(d) > 0, name == "flight_clean")
            self.says(text.format(a=whole(min(d)), b=whole(max(d)), c=whole(max(d)), m=whole(sum(d) / len(d))))

    def test_aircraft(self):
        a = WING["assumptions"]
        self.says(f"a rectangular wing of {a['span_m']:g} m span and aspect ratio {a['aspect_ratio']:g} on an aircraft of {a['mass_kg']:g} kg at sea level"), self.says(f"a drag coefficient of {a['rest_cd']:.3f}")
        names = [f"{l} against {c}" for l, c in SAME]

        def two(r):
            x = [sign(r[n]["aircraft"]) for n in names]
            return x[0] if x[0] == x[1] else f"{x[0]} and {x[1]}"
        q, real = ({(r["speed_m_s"], r["state"]): r for r in WING[k]} for k in ("speed", "measured"))
        want = [["Speed in m/s", "Lift coefficient", "Measured drag of the sections", "XFOIL, free transition", "XFOIL, transition fixed at 5 %"]] + [[f"{v}", f"{q[v, 'main']['cl']:.2f}", two(real[v, "measured, smooth"]), two(q[v, "main"]), two(q[v, "tripped"])] for v in (40, 50, 60, 70)]
        self.assertEqual(table("against a four-digit wing (two values: 12 and 15 % thickness):"), want)
        clean, rough = [r[50, k][n]["aircraft"] for r, k in ((q, "main"), (real, "measured, smooth")) for n in names], [real[50, "measured, rough"][n]["aircraft"] for n in names]
        self.assertLess(max(clean + rough), 0), self.says(f"For a whole light aircraft at 50 m/s that is {span(whole(x) for x in clean)} % less drag"), self.says(f"With NACA's rough nose {span(whole(x) for x in rough)} % less drag is left at 50 m/s")
        self.says("interpolated to the Reynolds number of the flight ({:.0f} to {:.0f} million)".format(q[40, "main"]["re_million"], q[70, "main"]["re_million"]))
        self.assertTrue(q[50, "main"]["cl"] < 0.3 < q[40, "main"]["cl"]), self.says("At 40 m/s the lift is above 0.3, where XFOIL misses the gain of the 12 % section.")
        e = WING["check_elliptic"]
        self.assertAlmostEqual(e["cl"], e["exact_cl"], 4), self.assertAlmostEqual(e["cdi"], e["exact_cdi"], 5)

    def test_limits(self):
        plain, same = at_03(6), at_03(6, "sharp") + at_03(6, "blunt")
        self.assertTrue(all(a < b < 0 for a, b in zip(plain * 2, same)))
        self.says(f"With the same trailing edge on both, sharp or blunt, the difference at Reynolds 6 million is {span(whole(x) for x in same)} % instead of {span(whole(x) for x in plain)} %")
        n = [[r["cd_change"]["0.3"] for r in RES["ncrit"] if r["laminar"] == "63-212" and r["re"] == k] for k in (1, 3, 6)]
        air = sorted({r["ncrit"] for r in RES["ncrit"]})
        self.says("For 12 % thickness and Ncrit {} to {} the difference is {} at Reynolds 1 million, {} at 3 million and {} at 6 million".format(air[0], air[-1], *(f"{sign(min(x))} to {sign(max(x))}" for x in n)))
        self.says("For 12 % thickness they are {}, {} and {} % at 3, 6 and 9 million".format(*(whole(measured(k)[0]) for k in (3, 6, 9))))
        self.says(f"XFOIL then gives a best lift-to-drag ratio of {span(r['best_ld_xfoil'] for r in ROUGH)}, NACA measured {span(r['best_ld_tunnel'] for r in ROUGH)}")
        missing = rows("missing.csv")
        self.says(f"- {len(missing):,} of the {len(missing) + lines('points.csv'):,} angles have no result."), self.assertGreater(sum(m["set"] == "tripped" for m in missing), len(missing) / 2)
        self.says(f"[All {lines('points.csv'):,} points]"), self.says(f"All {lines('runs.csv')} polars")

    def test_settings_and_design_lift(self):
        p = [r for r in rows("points.csv") if r["set"] == "main"]
        self.assertEqual({(r["ncrit"], r["panels"]) for r in p}, {("9", "200")})
        a, n = sorted({float(r["alpha"]) for r in p}), sorted({float(r["re_million"]) for r in p})
        self.assertEqual({y - x for x, y in zip(a, a[1:])}, {0.25})
        self.says(f"200 panels, free transition with Ncrit 9, angles from −{-a[0]:g} to {a[-1]:g} degrees in steps of 0.25, Reynolds numbers from {n[0]:g} to {n[-1]:g} million")
        self.assertEqual({r["transition_fixed_at"] for r in rows("points.csv") if r["set"] == "tripped"}, {"0.05"}), self.says("For the rough nose the same runs with the transition fixed at 5 % of the chord.")
        d = RES["design_lift"]
        self.assertEqual((d["0012"], d["64-012"], d["4412"], d["64-412"]), (0, 0, d["4415"], d["63-415"]))
        self.says(f"0 without camber, {d['4412']} for the 4412 and 4415, {d['64-412']} for the laminar sections with camber")
        own = [r["re"] for r in RES["max_lift"] if r["section"] == "2412"]
        self.assertEqual(TEXT.count("{}, {} and {} million".format(*own)), 2)
        lifts = [c["check"].split("at lift ")[1] for c in RES["checks"] if c["no"] == 5]
        self.says("at lift {}; XFOIL".format(lifts[0])), self.says("% at lift {} | 8 points".format(lifts[1]))
        f = RES["flight_against_tunnel"]
        self.assertTrue(f["lowest"] < 0 < f["mean"]), self.says(f"At lift below 0.5 its drag was on average {whole(f['mean'])} % above the wind-tunnel curve; single points lie between {whole(f['lowest'])} % below and {whole(f['highest'])} % above it.")
        rest = [100 * ((a + b + x) / (c + e + x) - 1) for r in WING["speed"] + WING["measured"] if (r["speed_m_s"], r["state"]) in ((50, "main"), (50, "measured, smooth")) for x in (0.012, 0.030) for (a, b), (c, e) in (r[f"{l} against {k}"]["drag"] for l, k in SAME)]
        self.assertLess(max(rest), 0), self.says(f"With 0.012 to 0.030 for the rest of the aircraft the saving at 50 m/s is {whole(max(rest))} to {whole(min(rest))} %.")

    def test_first_version(self):
        old, a, b = {r["section"]: r for r in rows("compare/first_version.csv")}, row("2412", 1), row("63-215", 1)
        t, n = old["2412"], old["63-215"]
        self.says(f"| {t['best_ld']} | {a['best_ld']} |"), self.says(f"| {n['best_ld']} | {b['best_ld']} |")
        self.says(f"| {whole(float(t['best_ld_at_3_million']))} and {whole(float(n['best_ld_at_3_million']))} | {SMOOTH['2412', 3]['best_ld_tunnel']} and {SMOOTH['63-215', 3]['best_ld_tunnel']}, measured |")
        self.says(f"| {t['cl_max']} and {n['cl_max']} | {a['clmax']['cl']:.2f} and {b['clmax']['cl']:.2f} |")
        x, y = (next(float(r["cd"]) for r in rows("points.csv") if (r["set"], r["section"], r["re_million"], r["ncrit"], r["panels"]) == ("main", s, "1", "9", "200") and float(r["alpha"]) == 4) for s in ("2412", "63-215"))
        self.says(f"| {float(t['cd_at_4_degrees']):.4f} and {float(n['cd_at_4_degrees']):.4f} | {x:.4f} and {y:.4f} |"), self.assertLess(abs(y / x - 1), 0.005), self.says("at 4 degrees both sections have the same drag")
        self.says(f"a {whole(100 * (float(n['best_ld']) / float(t['best_ld']) - 1))} % better lift-to-drag ratio"), self.says(f"its best ratio is {whole(100 * (b['best_ld'] / a['best_ld'] - 1))} % lower"), self.assertLess(b["best_ld"], a["best_ld"])
        self.says(f"The 42 % did not even fit its own drag values: {float(n['cd_at_4_degrees']):.4f} against {float(t['cd_at_4_degrees']):.4f} is {whole(100 * (float(n['cd_at_4_degrees']) / float(t['cd_at_4_degrees']) - 1))} % less")

    def test_shapes(self):
        """Trailing edge, camber and number of points, from the files that XFOIL read."""
        s = {f.stem: [tuple(map(float, l.split())) for l in f.read_text(encoding="ascii").splitlines()[1:]] for f in (DATA / "shapes").glob("*.dat")}
        a, b = (100 * (s[n][0][1] - s[n][-1][1]) for n in ("n2412", "n2415"))
        self.says(f"end {a:.2f} to {b:.1f} % of the chord thick"), self.assertEqual({s[n][0][1] - s[n][-1][1] for n in ("n63212", "n63215")}, {0})
        self.assertEqual({len(s["n63212"]), len(s["n63215"])}, {51}), self.says("the 51 points of the NACA table")

        def side(q, x):
            return next(b + (d - b) * (x - a) / (c - a) for (a, b), (c, d) in zip(q, q[1:]) if min(a, c) <= x <= max(a, c) and a != c)
        camber = 50 * (side(s["n63215"][:26], 0.5) + side(s["n63215"][25:], 0.5))
        self.says(f"| Camber of the NACA 63-215 | {next(r for r in rows('compare/first_version.csv') if r['section'] == '63-215')['camber_percent']} % | {camber:.1f} % |")

    def test_points_are_the_raw_files(self):
        raw = {}
        for f in (DATA / "polars").glob("*.txt"):
            for l in f.read_text(encoding="ascii").splitlines():
                v = l.split()
                if len(v) >= 7 and re.fullmatch(r"-?\d+\.\d+", v[0]):
                    raw.setdefault((f.stem, float(v[0])), [float(x) for x in v[1:7]])
        points = {(f"{r['set']}_{r['section']}_re{float(r['re_million']):g}_n{r['ncrit']}_x{float(r['transition_fixed_at']):g}_p{r['panels']}", float(r["alpha"])): [float(r[k]) for k in ("cl", "cd", "cdp", "cm", "xtr_top", "xtr_bottom")] for r in rows("points.csv")}
        self.assertEqual(points, raw)


if __name__ == "__main__":
    unittest.main()
