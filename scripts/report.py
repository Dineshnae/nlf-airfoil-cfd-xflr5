"""Write the report as one HTML page from the data files. Print it to PDF with any browser (A4, no margins added).

usage: report.py <data folder> <figures folder> <out.html> [font file]
"""
import base64
import csv
import json
import math
import pathlib
import re
import sys

D, F, OUT = (pathlib.Path(a) for a in sys.argv[1:4])
FONT = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None
R, W = json.loads((D / "results.json").read_text()), json.loads((D / "wing.json").read_text())
SAME = [("63-212", "2412"), ("63-215", "2415")]
POINTS, MISSING, POLARS = (sum(1 for _ in open(D / f)) - 1 for f in ("points.csv", "missing.csv", "runs.csv"))


def at_03(re, state="clean"):
    return [next(r for r in R["pairs"] if (r["laminar"], r["conventional"], r["re"], r["state"]) == (l, c, re, state))["cd_change"]["0.3"] for l, c in SAME]


def tunnel(re, surface="smooth"):
    return [next(r for r in R["second_reading"]["pairs"] if (r["laminar"], r["re"], r["surface"]) == (l, re, surface))["tunnel"]["0.3"] for l, _ in SAME]


def whole(x):
    return int(abs(x) + 0.5)


def pct(x):
    return ("+" if x > 0 else "−") * (whole(x) > 0) + f"{whole(x)} %"


def span(values):
    v = sorted({whole(x) for x in values})
    return f"{v[0]} to {v[-1]}" if len(v) > 1 else str(v[0])


def picture(name, width=100):
    return f'<img style="width:{width}%" src="data:image/svg+xml;base64,{base64.b64encode((F / f"{name}.svg").read_bytes()).decode()}" alt="">'


def table(head, rows, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"


def bold(x):
    return f"<b>{x}</b>"


saving = table(["Reynolds number", "12 % thick, XFOIL", "12 % thick, measured", "15 % thick, XFOIL", "15 % thick, measured"],
               [[name, pct(x[0]), m[0], pct(x[1]), m[1]] for name, x, m in (
                   ("1 million", at_03(1), ["not measured"] * 2), ("3 million", at_03(3), [bold(pct(y)) for y in tunnel(3)]), ("6 million", at_03(6), [bold(pct(y)) for y in tunnel(6)]),
                   ("9 million", at_03(9), [bold(pct(y)) for y in tunnel(9)]), ("6 million, rough nose", at_03(6, "tripped"), [bold(pct(y)) for y in tunnel(6, "rough")]))], "num")
best = {(r["section"], r["re"]): r for r in R["second_reading"]["sections"] if r["surface"] == "smooth"}
glide = table(["Reynolds number", "NACA 2412", "NACA 63-212", "NACA 2415", "NACA 63-215"],
              [[f"{n} million, {w}"] + [bold(best[c, n][k]) if w == "measured" else best[c, n][k] for c in ("2412", "63-212", "2415", "63-215")] for n in (3, 6, 9) for w, k in (("measured", "best_ld_tunnel"), ("XFOIL", "best_ld_xfoil"))], "num")
air = table(["Ncrit (lower: more turbulent air)", "Reynolds 1 million", "3 million", "6 million"],
            [[f"{n}" + (" (standard)" if n == 9 else "")] + [pct(next(r for r in R["ncrit"] if (r["laminar"], r["re"], r["ncrit"]) == ("63-212", m, n))["cd_change"]["0.3"]) for m in (1, 3, 6)] for n in (5, 9, 11, 13)], "num")
C = {n: [c for c in R["checks"] if c["no"] == n] for n in range(1, 7)}
num = lambda t: t.replace("-", "−")
met = lambda q: "met" if all(c["met"] for c in q) else "<b>missed</b>"
low = sorted(abs(int(t)) for c in C[4] for t in c["value"].replace("%", "").split())
checks = table(["Check", "Result", "Limit", ""], [
    ["Best lift-to-drag ratio against public XFOIL polars, NACA 2412", num(C[1][0]["value"]), "3 %", met(C[1][:1])],
    ["The same, NACA 63-215", num(C[1][1]["value"]), "3 %", met(C[1][1:])],
    ["Mean difference in drag against the same polars", " and ".join(c["value"] for c in C[2]), "3 %", met(C[2])],
    ["280 instead of 200 panels, best lift-to-drag ratio", f"at most {math.ceil(10 * max(abs(float(c['value'].split()[0])) for c in C[3])) / 10} %", "1 %", met(C[3])],
    ["Drag against the NACA tunnel at Reynolds 3 million, lift below 0.7", f"{low[0]} to {low[-1]} % too low", "15 %", met(C[4])],
    ["Difference in drag between 63-215 and 2412 at lift 0.26", num(C[5][0]["value"]), "8 points", met(C[5][:1])],
    ["The same at lift 0.39", num(C[5][1]["value"]), "8 points", met(C[5][1:])],
    ["Maximum lift against the tunnel", num(" and ".join(c["value"].split(", ")[-1] for c in C[6])), "15 %", met(C[6])]])
names = [f"{l} against {c}" for l, c in SAME]
rough_nose = [r[n]["aircraft"] for r in W["measured"] if r["state"] == "measured, rough" for n in names]
real = {(r["speed_m_s"], r["state"]): r for r in W["measured"]}
two = lambda r: " and ".join(dict.fromkeys(pct(r[n]["aircraft"]) for n in names))
q = {(r["speed_m_s"], r["state"]): r for r in W["speed"]}
wing = table(["Speed", "Lift coefficient", "Reynolds number", "Measured drag of the sections", "XFOIL, free transition", "XFOIL, fixed at 5&nbsp;%"],
             [[f"{v} m/s", f"{q[v, 'main']['cl']:.2f}", f"{q[v, 'main']['re_million']:.1f} million", bold(two(real[v, "measured, smooth"])), two(q[v, "main"]), two(q[v, "tripped"])] for v in (40, 50, 60, 70)], "num")
rest = [100 * ((a + b + x) / (c + e + x) - 1) for r in (q[50, "main"], real[50, "measured, smooth"]) for x in (0.012, 0.030) for (a, b), (c, e) in (r[n]["drag"] for n in names)]
A = W["assumptions"]
Q = R["second_reading"]
far = math.ceil(max(abs(r["tunnel"]["0.3"] - r["xfoil"]["0.3"]) for r in Q["pairs"]))
cruise = {s: [x for r in Q["sections"] if (r["section"], r["surface"]) == (s, "smooth") for x in r["at_cruise_lift"]] for s in ("2412", "2415", "63-215", "63-212")}
three = cruise["2412"] + cruise["2415"] + cruise["63-215"]
grains = [x for r in Q["sections"] if r["surface"] == "rough" for x in (r["drag_difference_from"], r["drag_difference_to"])]
fixed = [r["difference"] for r in R["fixed_transition"]]
marks = C[4][1]["with_the_markers_of_the_plot"]
high = next(r for r in R["max_lift"] if (r["section"], r["re"]) == ("2415", 3))["difference"]


def upto(lam):
    off = {x: max(abs(r["tunnel"][x] - r["xfoil"][x]) for r in Q["pairs"] if r["laminar"] == lam) for x in Q["pairs"][0]["tunnel"]}
    return f"{float(min(x for x in off if off[x] > far)) - 0.1:.1f}"


def similar(re):
    """Measured differences of the three similar pairs, in whole percent."""
    return [whole(r["tunnel"]) for r in R["similar_pairs"] if r["re"] == re]


old = {r["section"]: r for r in csv.DictReader(open(D / "compare" / "first_version.csv"))}
new = {s: next(r for r in R["table"] if (r["section"], r["re"], r["state"]) == (s, 1, "clean")) for s in ("2412", "63-215")}
at4 = [next(float(r["cd"]) for r in csv.DictReader(open(D / "points.csv")) if (r["set"], r["section"], r["re_million"], r["ncrit"], r["panels"]) == ("main", s, "1", "9", "200") and float(r["alpha"]) == 4) for s in ("2412", "63-215")]
six, same = at_03(6), at_03(6, "sharp") + at_03(6, "blunt")
hard = {s: [x for r in Q["sections"] if (r["section"], r["surface"]) == (s, "smooth") for x in r["at_high_lift"]] for s in ("2412", "2415", "63-212", "63-215")}
steep = [x for r in Q["sections"] if r["surface"] == "rough" for x in r["at_high_lift"]]
nose = {k: sorted(r[k] for r in Q["sections"] if r["surface"] == "rough") for k in ("best_ld_xfoil", "best_ld_tunnel")}
flight = [r["difference"] for r in R["flight_clean"]]
assert max(three + grains + fixed + marks + steep) < 0 < max(cruise["63-212"])
alike = [("64-012", "64(1)-012 against 0012"), ("64-412", "64(1)-412 against 4412"), ("63-415", "63(2)-415 against 4415")]
gap = math.ceil(max(abs(r["xfoil"] - r["tunnel"]) for r in R["similar_pairs"]))
bare = lambda x: pct(x).removesuffix(" %")
pairs = table(["Reynolds number"] + [n for _, n in alike],
              [[f"{re:g} million"] + [f"{bold(bare(r['tunnel']))} / {bare(r['xfoil'])}" for lam, _ in alike for r in R["similar_pairs"] if (r["laminar"], r["re"]) == (lam, re)] for re in sorted({r["re"] for r in R["similar_pairs"]})], "num")
choice = {k: whole(v["largest_gap"]) for k, v in R["similar_choices"].items()}
lifts = sorted(choice[k] for k in ("lift 0.4", "lift 0.6", "lowest drag"))
later = math.ceil(max(v["largest_gap_from_6_million"] for k, v in R["similar_choices"].items() if "," not in k))
both = [span(v[key] for k, v in R["similar_choices"].items() if "," in k) for key in ("largest_gap", "largest_gap_from_6_million")]      # lift and Ncrit changed together
assert max(v["at_re"] for v in R["similar_choices"].values()) < 6 and max(lifts) < choice["Ncrit 11"]
single, theory, flown = R["similar_single_sections"], R["design_lift"], R["flight_against_tunnel"]
plot = {(r["section"], r["re_million"]): float(r["cd"]) for r in csv.DictReader(open(D / "compare" / "similar_sections.csv"))}
fourth = [whole(100 * (plot["64-415", n] / plot["4415", n] - 1)) for n in ("0.7", "1")]
glide_3 = [whole(100 * (best[l, 3]["best_ld_tunnel"] / best[c, 3]["best_ld_tunnel"] - 1)) for l, c in SAME]
at_50 = [r[50, k][n]["aircraft"] for r, k in ((q, "main"), (real, "measured, smooth")) for n in names]
spread = max(max(best[s, n]["best_ld_tunnel"] for s in hard) / min(best[s, n]["best_ld_tunnel"] for s in hard) for n in (6, 9))
font = f"@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{base64.b64encode(FONT.read_bytes()).decode()}) format('woff2');font-weight:100 900;font-stretch:62% 125%}}" if FONT else ""


def page(n, body):
    return f"<section>{body}<footer><span>Does a laminar-flow airfoil save drag?</span><span>{n}</span></footer></section>"


html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Does a laminar-flow airfoil save drag?</title><style>
{font}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font:10.2pt/1.5 Archivo,"Segoe UI",Arial,sans-serif;color:#10191b;font-variant-numeric:tabular-nums}}
section{{width:210mm;height:297mm;padding:17mm 19mm 15mm;position:relative;break-after:page;overflow:hidden}}
section:last-child{{break-after:auto}}
h1{{font-size:27pt;line-height:1.08;margin:0 0 3mm;font-weight:680;letter-spacing:-.01em}}
h2{{font-size:13.5pt;margin:6mm 0 2mm;font-weight:660}}h2:first-child{{margin-top:0}}
p{{margin:0 0 2.6mm;max-width:165mm}}.soft,small{{color:#4b5b60}}small{{font-size:8.6pt;line-height:1.4;display:block}}
.answer{{border-top:2px solid #10191b;border-bottom:1px solid #d5dfe0;padding:4mm 0 2mm;margin:5mm 0;font-size:11.4pt;line-height:1.5}}
img{{width:100%;display:block;margin:2mm 0 1mm}}
table{{width:100%;border-collapse:collapse;margin:2mm 0 3.5mm;font-size:9.2pt;line-height:1.35}}
th{{text-align:left;font-weight:640;border-bottom:1.4px solid #10191b;padding:1.3mm 2mm 1.3mm 0;vertical-align:bottom}}
td{{border-bottom:1px solid #d5dfe0;padding:1.3mm 2mm 1.3mm 0;vertical-align:top}}
.num th:not(:first-child),.num td:not(:first-child){{text-align:right}}
a{{color:inherit}}ul{{margin:0 0 3mm;padding-left:5mm;max-width:168mm}}li{{margin-bottom:1.2mm}}
footer{{position:absolute;left:19mm;right:19mm;bottom:8mm;display:flex;justify-content:space-between;color:#4b5b60;font-size:8.4pt}}
</style></head><body>
{page(1, f'''<p class="soft">Dinesh Natarajan, aerospace engineer (MSc) · 29 December 2026 · second version</p>
<h1>Does a laminar-flow airfoil save drag?</h1>
<p class="soft">XFOIL study: the NACA 63 series, designed for laminar flow, against ordinary NACA four-digit sections of the same thickness, compared with NACA wind-tunnel data. How it was made: section 10.</p>
<div class="answer"><p>Yes, if the wing is clean and fast enough. At cruise lift the 63-series section then has about a fifth less drag. For a whole light aircraft at 50 m/s that is {span(at_50)} % less drag in the example of section 6. With a rough nose most of it is gone.</p>
<ul><li>At a lift coefficient of 0.3 and Reynolds 6 million, XFOIL gives a 63-series section <b>{span(six)} % less drag</b> than a four-digit section of the same thickness. The NACA wind tunnel measured {whole(tunnel(6)[0])} % less for 12 % thickness and {whole(tunnel(6)[1])} % less for 15 %. With a rough nose only {span(at_03(6, "tripped") + tunnel(6, "rough"))} % less drag is left.</li>
<li>At Reynolds 1 million and the same lift XFOIL shows no clear gain. Three similar pairs from NACA's tests, at their design lift: no gain for the pair without camber, {similar(1)[1]} and {similar(1)[2]} % less drag for the two pairs with camber.</li>
<li>The best lift-to-drag ratio shows no clear gain. In the wind tunnel all four sections lie within {math.ceil(100 * (spread - 1))} % of each other at Reynolds 6 and 9 million; at 3 million the laminar section is {glide_3[0]} % better at 12 % thickness and {glide_3[1]} % worse at 15 %.</li>
<li>How sure: five of the six limits set before the runs were met. The missed one: the drag of a single section comes out {low[0]} to {low[-1]} % too low, the limit was 15 %. The difference between two sections at lift 0.3 agrees with the tunnel to within {far} points.</li></ul></div>
{picture("saving_over_reynolds", 95)}
<small>Figure 1. Drag of the 63-series section against the four-digit section of the same thickness, at a lift coefficient of 0.3. Below zero the laminar section is better. The triangles are other sections: three similar pairs at their measured design lift, drawn below 3 million only. Do not compare them with the lines; XFOIL's values for them are in the second table of section 2.</small>''')}
{page(2, f'''<h2>1. Question and method</h2>
<p>NACA designed the 63 series to keep the flow laminar over a long part of the chord. How much drag does that save, at which lift and at which Reynolds number, and what is left with a rough nose? The study compares sections of equal thickness, because thickness alone changes the drag: 63(1)-212 with 2412, and 63(2)-215 with 2415.</p>
<p>XFOIL 6.99 couples a panel method with the boundary-layer equations. Setting: 200 panels, incompressible flow, free transition with Ncrit 9, angles from −5 to 20 degrees in steps of 0.25, Reynolds numbers from 0.5 to 9 million. For the rough nose the same runs with the transition fixed at 5 % of the chord. {POLARS} polars gave {POINTS:,} points.</p>
<h2>2. Results</h2>
<p>Drag of the 63-series section against the four-digit section at a lift coefficient of 0.3:</p>{saving}
<p>NACA Report 824 has the 2412 at Reynolds 3.1, 5.7 and 8.9 million, and none of the four sections below 3 million. NACA Technical Note 1945 has 15 other sections down to 0.7 million and plots the drag of each at its measured design lift. The note forms no pairs; this study chose three pairs of equal thickness. Only the 63(2)-415 is of the 63 series. Drag of the laminar section against the four-digit section in %, measured / XFOIL:</p>{pairs}
<p>XFOIL is within {gap} points of the measured difference in all {len(R["similar_pairs"])} comparisons, with Ncrit 9 and the design lift from theory. With another lift or with Ncrit 11 the largest gap is {lifts[0]} to {choice["Ncrit 11"]} points, always below Reynolds 6 million (section 7). The drag itself comes out {whole(single["highest"])} to {whole(single["lowest"])} % too low for all six sections.</p>
<p>In XFOIL the 12 % pair of this study behaves like the first pair, the one without camber: at 1 million the NACA 2412 itself keeps the flow laminar as far back as the 63-212 (to 62 % of the chord on top and 78 % below, against 63 and 69 %). NACA suspected the same reason for the smaller gain at low Reynolds numbers, and a second one: laminar flow that separates on the 6-series sections (Technical Note 1945, page 10).</p>''')}
{page(3, f'''<p style="margin-bottom:5mm">In the tunnel the 12 % pair is closer to the second pair: {whole(tunnel(3)[0])} and {whole(tunnel(6)[0])} % less drag at 3 and 6 million, against {similar(3)[0]} and {similar(6)[0]} % for the first pair and {span([similar(3)[1], similar(6)[1]])} % for the second. So a gain at 1 million and lift 0.3 is possible, although XFOIL shows none there.</p>
{picture("polars_re6")}
<small>Figure 2. Drag over lift at Reynolds 6 million. In the tunnel and in XFOIL the 63 series has low drag only inside a narrow range of lift around its design value of 0.2.</small>
<p style="margin-top:5mm">Best lift-to-drag ratio, smooth surface. Measured: the best single point of the plot. The NACA 2412 stands at Reynolds 3.1, 5.7 and 8.9 million, measured and calculated.</p>{glide}
<p>In the tunnel all four sections are about equal at 6 and 9 million. At 3 million the NACA 63-212 is {glide_3[0]} % better than the 2412, and the 63-215 is {glide_3[1]} % worse than the 2415.</p>
<p>This does not contradict the lower drag at cruise lift: the best lift-to-drag ratio mostly lies far above the range of low drag. There, at lift 0.6 to 1.1, XFOIL gives the four-digit sections {span(hard["2412"] + hard["2415"])} % too little drag, the laminar ones at most {whole(min(hard["63-212"] + hard["63-215"]))} %. So only the measured ratios count.</p>''')}
{page(4, f'''<h2>3. Checks</h2>
<p>The six limits were written down before the runs. No limit was moved. Plan and results came online together, so the history of the repository does not show the order. The first three checks test the runs, the last three compare with the wind tunnel.</p>{checks}
<ul><li>In the first run the NACA 2412 missed the first limit: 3.2 % instead of 3 %. The cause was the shape. XFOIL's built-in NACA 2412 adds the thickness vertically, NACA adds it at right angles to the mean line. With NACA's shape the limit is met.</li>
<li>For the NACA 63-215 the plan took NACA's smoothed curve as printed in a later catalogue. With the points of the original plot the limit for the drag is missed as well: {span(marks)} % too low at lift 0 to 0.7.</li>
<li>The limit of 8 points is wide for a difference of this size. The first table of section 2, at equal thickness, is the better test.</li>
<li>The NACA 2415 was not part of the check of maximum lift. There XFOIL gives {whole(high)} % too much at Reynolds 3 million.</li></ul>
<h2>4. Compared after the runs</h2>
<p>After the first run more measured values were read from the original plots: {Q["points"]} points for all four sections, the similar pairs, and NASA tests with transition fixed at 5 % of the chord, as in the calculation. The plan has no limits for them.</p>
<ul><li>At lift 0.3 XFOIL gives the difference between the sections to within {far} percentage points in all eight comparisons. For 12 % thickness this holds up to lift {upto("63-212")}, for 15 % up to {upto("63-215")}. Above that XFOIL gives the four-digit sections too little drag, and for the NACA 63-212 it ends the range of low drag too early.</li>
<li>The drag of a single smooth section is less exact. At lift 0 to 0.45 XFOIL is {span(three)} % too low for three sections. For the NACA 63-212 it lies between {whole(min(cruise["63-212"]))} % too low and {whole(max(cruise["63-212"]))} % too high.</li>
<li>With transition fixed at 5 % XFOIL is {span(fixed)} % too low at lift 0.15 to 0.7. This was measured in flight on a wing with the NACA 63-215 and in a wind tunnel on the NACA 2412. On the same wing in flight with free transition XFOIL is {whole(sum(flight) / len(flight))} % too low on average; single points lie between {whole(min(flight))} % too low and {whole(max(flight))} % too high.</li>
<li>NACA's rough nose carried coarse grains, harsher than normal wear in service (Report 824, page 24). There XFOIL is {span(grains)} % too low at lift 0 to 0.7, and up to {whole(min(steep))} % above that. Only the difference between the sections can be compared.</li></ul>''')}
{page(5, f'''<h2>5. How sure is the difference?</h2>
<p>XFOIL needs a number for the turbulence of the air, Ncrit. Drag of NACA 63-212 against 2412 at lift 0.3:</p>{air}
<p>At 1 million the sign depends on this number, so XFOIL alone cannot decide it there. From 3 million on the laminar section is better with every value.</p>
<p>Part of the difference comes from the trailing edge. NACA's four-digit sections end 0.25 to 0.3 % of the chord thick, the 63 series ends sharp. With the same trailing edge on both, sharp or blunt, the difference at 6 million is {span(same)} % instead of {span(six)} %. The measured differences are uncertain by a few points: for 12 % thickness they are {", ".join(str(whole(tunnel(n)[0])) for n in (3, 6))} and {whole(tunnel(9)[0])} % at 3, 6 and 9 million, and NACA's averaged lines for the minimum drag give 23 % at 6 million (Report 824, figure 12).</p>
<h2>6. What it means for an aircraft</h2>
<p>An example: a rectangular wing of {A["span_m"]:g} m span and aspect ratio {A["aspect_ratio"]:g} on an aircraft of {A["mass_kg"]:g} kg at sea level. The rest of the aircraft gets a drag coefficient of {A["rest_cd"]:.3f}, an assumption. Lifting-line theory adds the induced drag. Drag of the whole aircraft with a 63-series against a four-digit wing (two values: 12 and 15 % thickness):</p>{wing}
<p>The fourth column takes the drag that NACA measured on smooth models at 3, 6 and 9 million, interpolated to the Reynolds number of the flight. With 0.012 to 0.030 for the rest of the aircraft the saving at 50 m/s is {whole(max(rest))} to {whole(min(rest))} %. With NACA's rough nose {span(rough_nose)} % less drag is left at 50 m/s. At 40 m/s the lift is above 0.3, where XFOIL misses the gain of the 12 % section.</p>
<p>The saving needs a smooth wing: waves and steps small enough for laminar flow, and few insects on the nose. NASA measured such a wing in flight, a composite wing with the NACA 63-215 and no special preparation of its contour. At lift below 0.5 its drag was on average {whole(flown["mean"])} % above the wind-tunnel curve; single points lie between {whole(flown["lowest"])} % below and {whole(flown["highest"])} % above it.</p>
<p>Ordinary wings of the 1940s did not reach this. Sections as aircraft makers delivered them had a minimum drag coefficient of about 0.0070 to 0.0080 in nearly all cases, whatever the section. NACA concluded that the type of section made little difference there, but only for the Reynolds numbers of military aircraft (Report 824, page 27). At 9 to 10 million, nearer to this example, two of the three pairs of delivered sections in that report still show 22 and 41 % less drag for the laminar section (figures 30 and 31); the third shows almost no difference (figure 32).</p>''')}
{page(6, f'''<h2>7. Limits</h2>
<ul><li>The result holds for the 63 series with a design lift of 0.2. The other laminar sections were calculated only to compare XFOIL with the tunnel. In NACA's tests at Reynolds 6 million the 63 series has 22 to 23 % less minimum drag than the four-digit sections, the 65 series about 31 % and the 66 series about 43 % (Report 824, figure 12). For 6-series sections with a design lift of 0.4 NACA reports higher best lift-to-drag ratios than for the NACA 23012 (page 18).</li>
<li>The agreement with the similar pairs depends on two choices. NACA does not print the design lift that it measured, so XFOIL's drag is taken at the design lift from theory: {theory["0012"]} without camber, {theory["4412"]} for the 4412 and 4415, {theory["64-412"]} for the laminar sections with camber. The measured one can differ from it (Report 824, page 18). With a lift of 0.4 or 0.6 for the 4412 and 4415, or with the lowest drag of each section, the largest gap between XFOIL and NACA is {lifts[0]} to {lifts[-1]} points instead of {gap}. With Ncrit 11 instead of 9 it is {choice["Ncrit 11"]} points. At 6 and 9 million the gap stays within {later} points in all these cases. With lift and Ncrit both changed it is {both[0]} points, and {both[1]} points at 6 and 9 million. The XFOIL manual gives Ncrit 9 for an average wind tunnel and 10 to 12 for a clean one. The plan fixed 9, the standard value, before the runs.</li>
<li>Technical Note 1945 has three more laminar sections of 15 % thickness, from the 64, 65 and 66 series, which are left out here. With the 64(2)-415 against the 4415 the gain at low Reynolds numbers is smaller than with the 63(2)-415: {fourth[0]} % more drag at 0.7 million and {fourth[1]} % less at 1 million. From 2 million on both gain about the same.</li>
<li>Transition fixed at 5 % of the chord is not the same as a rough nose: XFOIL then gives a best lift-to-drag ratio of {nose["best_ld_xfoil"][0]} to {nose["best_ld_xfoil"][-1]}, NACA measured {nose["best_ld_tunnel"][0]} to {nose["best_ld_tunnel"][-1]}. Only the drag at cruise lift is therefore compared.</li>
<li>NACA's values are for smooth models of 61 cm chord in very quiet air, corrected for the tunnel walls. They were read from published plots. Other tunnels differ by more than the reading error of 0.0001.</li>
<li>Sections only: two-dimensional, incompressible flow, no flap, no waviness, no rivets, no insects.</li>
<li>{MISSING:,} of the {POINTS + MISSING:,} angles have no result. XFOIL did not converge there, or it had stopped at a lower angle before. Most of them belong to the runs with fixed transition, which break off at high angles.</li></ul>
<h2>8. What was wrong in the first version</h2>
<p>The first version of May 2026 gave the NACA 63-215 a {whole(100 * (float(old["63-215"]["best_ld"]) / float(old["2412"]["best_ld"]) - 1))} % better lift-to-drag ratio and 42 % less drag than the NACA 2412. The 42 % did not even fit its own drag values: 0.0116 against 0.0159 is 27 % less. It called itself validated, but gave no number for any comparison. Its values match neither XFOIL nor the wind tunnel.</p>
{table(["", "First version", "This study"], [["Best lift-to-drag ratio at Reynolds 1 million, NACA 2412", old["2412"]["best_ld"], new["2412"]["best_ld"]], ["The same, NACA 63-215", old["63-215"]["best_ld"], new["63-215"]["best_ld"]], ["Best ratio at Reynolds 3 million, NACA 2412 and 63-215", " and ".join(str(whole(float(old[s]["best_ld_at_3_million"]))) for s in ("2412", "63-215")), " and ".join(str(best[s, 3]["best_ld_tunnel"]) for s in ("2412", "63-215")) + ", measured"], ["Drag at 4 degrees, Reynolds 1 million, NACA 2412 and 63-215", " and ".join(f"{float(old[s]['cd_at_4_degrees']):.4f}" for s in ("2412", "63-215")), " and ".join(f"{x:.4f}" for x in at4)], ["Maximum lift coefficient, NACA 2412 and 63-215", f"{old['2412']['cl_max']} and {old['63-215']['cl_max']}", f"{new['2412']['clmax']['cl']:.2f} and {new['63-215']['clmax']['cl']:.2f}"], ["Camber of the NACA 63-215", "2 %", "1.1 %"], ["Sections compared", "12 % against 15 % thickness", "equal thickness"]])}
<p>XFLR5 uses XFOIL, so the numbers should have matched. The project files of the first version were never published, so the cause cannot be traced here.</p>''')}
{page(7, f'''{picture("first_version", 88)}
<small>Figure 3. Lift-to-drag ratio at Reynolds 1 million: this study, and the two best values of the first version.</small>
<h2>9. Sources and data</h2>
<ul><li>I. H. Abbott, A. E. von Doenhoff, L. S. Stivers: Summary of Airfoil Data, NACA Report 824, 1945</li>
<li>L. K. Loftin, H. A. Smith: Aerodynamic Characteristics of 15 NACA Airfoil Sections at Seven Reynolds Numbers, NACA Technical Note 1945, 1949</li>
<li>B. J. Holmes, C. J. Obara, L. P. Yip: Natural Laminar Flow Experiments on Modern Airplane Surfaces, NASA TP-2256, 1984</li>
<li>E. J. Rodgers, H. C. Seetharam, W. H. Wentz: Experimental Studies of Flow Separation of Three Airfoils at Low Speeds, NASA CR-3530, 1982</li>
<li>F. Bertagnolio et al.: Wind Turbine Airfoil Catalogue, Risø-R-1280, 2001</li>
<li>M. Drela: XFOIL. 63-series shapes: UIUC Airfoil Coordinates Database. Public polars: airfoiltools.com</li></ul>
<p>Data, scripts and plan: <a href="https://github.com/Dineshnae/nlf-airfoil-cfd-xflr5">github.com/Dineshnae/nlf-airfoil-cfd-xflr5</a></p>
<h2>10. How it was made</h2>
<p>The first version, made with XFLR5, and the decision to run the study again: Dinesh Natarajan. The plan, the runs, the scripts, the tunnel readings and the texts of this version: AI coding agents (Claude Code), on 29 December 2026. Other agents were asked to refute the result; what they found is built in.</p>''')}
</body></html>
"""
OUT.write_text(re.sub(r"(\d) (%|million|m/s|points)", "\\1&nbsp;\\2", html), encoding="utf-8", newline="\n")      # a number and its unit stay on one line
print("report written")
