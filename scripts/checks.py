"""Evaluate the polars and hold them against the limits of PLAN.md. Writes results.json.

usage: checks.py <data folder> [folder with the public polars of airfoiltools.com]

The public polars are not part of the repository (their owner asks for permission).
Without them the values of checks 1 and 2 are taken over from the stored results.json.
"""
import collections
import csv
import json
import math
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
PUB = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
SECTIONS = ("2412", "2415", "63-212", "63-215")
PAIRS = (("63-212", "2412"), ("63-215", "2415"))                  # equal thickness
LIFTS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)
P = collections.defaultdict(dict)
for r in csv.DictReader(open(D / "points.csv", encoding="ascii")):
    P[r["set"], r["section"], float(r["re_million"]), int(r["ncrit"]), int(r["panels"])][float(r["alpha"])] = tuple(float(r[k]) for k in ("cl", "cd", "cm", "xtr_top", "xtr_bottom"))
RE = sorted({k[2] for k in P if k[0] == "main"})


def polar(section, re, state="clean", ncrit=9, panels=200):
    """state: clean (free transition), tripped (transition fixed at 5 % of the chord), sharp and blunt (clean, with the other kind of trailing edge)"""
    kind = {"clean": "main" if ncrit == 9 and panels == 200 else "air" if panels == 200 else "panels"}.get(state, state)
    return P.get((kind, section, float(re), ncrit, panels), {})


def branch(p):
    """The points from the lowest angle up to the first maximum of lift."""
    out, top = [], -9
    for a in sorted(p):
        if p[a][0] < top - 0.02:
            break
        top = max(top, p[a][0])
        out.append((a,) + p[a])
    return out


def at_cl(p, cl, k=1):
    b = branch(p)
    for u, v in zip(b, b[1:]):
        if u[1] <= cl <= v[1] and v[1] > u[1]:
            return u[k + 1] + (v[k + 1] - u[k + 1]) * (cl - u[1]) / (v[1] - u[1])
    return None


def best(p):
    """Best lift-to-drag ratio: value, angle, lift, drag."""
    return max((v[0] / v[1], a, v[0], v[1]) for a, v in p.items())


def clmax(p):
    """The first maximum of lift, or nothing if the lift still rises at the last converged angle."""
    t = max(branch(p), key=lambda v: v[1])
    return None if t[0] == max(p) else dict(cl=round(t[1], 3), alpha=t[0])


def change(a, b):
    return None if a is None or b is None else 100 * (a / b - 1)


def rounded(x, n=4):
    return None if x is None else round(x, n)


def at_re(section, re, cl, state="clean"):
    """Drag at a lift and a Reynolds number between two polars (logarithmic; beyond 9 million the last two polars are extended)."""
    lo, hi = next(((a, b) for a, b in zip(RE, RE[1:]) if a <= re <= b), tuple(RE[-2:]))
    a, b = (at_cl(polar(section, x, state), cl) for x in (lo, hi))
    return None if a is None or b is None else math.exp(math.log(a) + math.log(b / a) * math.log(re / lo) / math.log(hi / lo))


def rows(name):
    with open(D / "compare" / name, encoding="ascii") as f:
        return list(csv.DictReader(f))


def between(q, x):
    q = sorted(q)
    return next((b + (d - b) * (x - a) / (c - a) for (a, b), (c, d) in zip(q, q[1:]) if a <= x <= c), None)


res = {"table": [], "pairs": [], "ncrit": [], "panels": [], "checks": []}
for s in SECTIONS:
    for state in ("clean", "tripped", "sharp", "blunt"):
        for re in RE:
            p = polar(s, re, state)
            if p:
                b = best(p)
                res["table"].append(dict(section=s, re=re, state=state, best_ld=rounded(b[0], 1), best_ld_cl=rounded(b[2], 3), best_ld_cd=rounded(b[3], 5), clmax=clmax(p), cdmin=min(v[1] for v in p.values()),
                                         cd={f"{c:.1f}": rounded(at_cl(p, c), 5) for c in LIFTS}, transition_at_03=[rounded(at_cl(p, 0.3, k), 2) for k in (3, 4)], points=len(p)))
for lam, con in PAIRS + (("63-215", "2412"),):
    for state in ("clean", "tripped", "sharp", "blunt"):              # sharp and blunt: the same trailing edge on both
        for re in RE:
            a, b = polar(lam, re, "clean" if state == "sharp" else state), polar(con, re, "clean" if state == "blunt" else state)
            if a and b:
                res["pairs"].append(dict(laminar=lam, conventional=con, re=re, state=state, best_ld_change=rounded(change(best(a)[0], best(b)[0])),
                                         cd_change={f"{c:.1f}": rounded(change(at_cl(a, c), at_cl(b, c))) for c in LIFTS}))
for lam, con in PAIRS:
    for re in (1, 3, 6):
        for n in (5, 9, 11, 13):
            a, b = polar(lam, re, ncrit=n), polar(con, re, ncrit=n)
            res["ncrit"].append(dict(laminar=lam, conventional=con, re=re, ncrit=n, cd_change={f"{c:.1f}": rounded(change(at_cl(a, c), at_cl(b, c))) for c in (0.2, 0.3, 0.4, 0.6)}))
for s in ("2412", "63-215"):
    for re in (1, 6):
        for n in (120, 160, 200, 240, 280):
            p = polar(s, re, panels=n)
            res["panels"].append(dict(section=s, re=re, panels=n, best_ld=best(p)[0], cd_at_03=rounded(at_cl(p, 0.3), 5)))


def check(no, text, value, limit, ok, **more):
    res["checks"].append(dict(no=no, check=text, value=value, limit=limit, met=bool(ok), **more))
    print(f"{no}. {'met   ' if ok else 'MISSED'} {text}: {value} (limit {limit})")


if PUB:
    for s, f in (("2412", "naca2412-il-1000000.csv"), ("63-215", "n63215-il-1000000.csv")):
        pub = {}
        for l in (PUB / f).read_text().splitlines():
            c = l.split(",")
            try:
                pub[float(c[0])] = (float(c[1]), float(c[2]))
            except (ValueError, IndexError):
                pass
        mine = polar(s, 1)
        a, b = best(mine)[0], max(v[0] / v[1] for v in pub.values())
        check(1, f"NACA {s}, best lift-to-drag ratio against the public polar", f"{a:.1f} against {b:.1f}, {change(a, b):+.1f} %", "3 %", abs(change(a, b)) <= 3)
        d = [abs(change(mine[x][1], pub[x][1])) for x in pub if -4 <= x <= 8 and x in mine]
        check(2, f"NACA {s}, mean difference in drag over {len(d)} angles", f"{sum(d) / len(d):.1f} %", "3 %", sum(d) / len(d) <= 3)
elif (D / "results.json").exists():
    for c in json.loads((D / "results.json").read_text())["checks"]:
        if c["no"] in (1, 2):
            s = c["check"].split(",")[0].removeprefix("NACA ")
            if c["no"] == 1 and not c["value"].startswith(f"{best(polar(s, 1))[0]:.1f} against"):
                sys.exit(f"The stored check 1 does not belong to this polar of the NACA {s}. Give the folder with the public polars.")
            res["checks"].append(c)
            print(f"{c['no']}. stored {c['check']}: {c['value']} (limit {c['limit']})")
for s in ("2412", "63-215"):
    for re in (1, 6):
        q = {r["panels"]: r["best_ld"] for r in res["panels"] if r["section"] == s and r["re"] == re}
        check(3, f"NACA {s}, Reynolds {re} million, best lift-to-drag ratio with 280 against 200 panels", f"{change(q[280], q[200]):+.2f} %", "1 %", abs(change(q[280], q[200])) < 1)

# checks 4 to 6: the tunnel values that were read before the runs
OWN = {("2412", 3.1): P["tunnel", "2412", 3.1, 9, 200], ("2412", 5.7): P["tunnel", "2412", 5.7, 9, 200], ("2412", 8.9): P["tunnel", "2412", 8.9, 9, 200], ("63-215", 3.0): polar("63-215", 3)}
res["tunnel"] = []
for r in rows("tunnel.csv"):
    p = OWN[r["section"], float(r["re_million"])] if r["surface"] == "smooth" else polar("2412", 6, "tripped")
    c, cl, cd = at_cl(p, float(r["cl"])), float(r["cl"]), float(r["cd"])
    res["tunnel"].append(dict(section=r["section"], re=float(r["re_million"]), surface=r["surface"], cl=cl, cd_tunnel=cd, cd_xfoil=rounded(c, 5), difference=rounded(change(c, cd))))
for s, re, what in (("2412", 3.1, "measured points"), ("63-215", 3.0, "values of the faired NACA curve")):
    d = [t["difference"] for t in res["tunnel"] if (t["section"], t["re"], t["surface"]) == (s, re, "smooth") and t["cl"] < 0.7]
    more = {}
    if s == "63-215":                       # the plan took the curve as printed in Risoe-R-1280; these are the markers of the NACA plot itself
        more["with_the_markers_of_the_plot"] = [rounded(change(at_cl(OWN[s, re], float(r["cl"])), float(r["cd"]))) for r in rows("tunnel_all.csv") if (r["section"], float(r["re_million"]), r["surface"]) == (s, re, "smooth") and 0 <= float(r["cl"]) < 0.7]
    check(4, f"NACA {s}, drag at {len(d)} {what} below lift 0.7, Reynolds {re:g} million", " ".join(f"{b:+.0f} %" for b in d), "15 % each", max(map(abs, d)) <= 15, **more)
smooth = {k: [(t["cl"], t["cd_tunnel"]) for t in res["tunnel"] if (t["section"], t["re"], t["surface"]) == (*k, "smooth")] for k in OWN}
for cl in (0.256, 0.392):
    m = change(between(smooth["63-215", 3.0], cl), between(smooth["2412", 3.1], cl))
    x = change(at_cl(OWN["63-215", 3.0], cl), at_cl(OWN["2412", 3.1], cl))
    other = {str(n): rounded(change(at_cl(polar("63-215", 3, ncrit=n), cl), at_cl(polar("2412", 3, ncrit=n), cl))) for n in (5, 11, 13)}
    check(5, f"63-215 against 2412 at lift {cl:.2f}", f"XFOIL {x:+.0f} %, tunnel {m:+.0f} %", "8 points apart", abs(x - m) <= 8, tunnel=rounded(m), xfoil_with_other_ncrit=other)
res["max_lift"] = []
for r in rows("tunnel_max_lift.csv"):
    s, re, t = r["section"], float(r["re_million"]), float(r["cl_max"])
    m = clmax(OWN.get((s, re)) or polar(s, re))
    res["max_lift"].append(dict(section=s, re=re, tunnel=t, xfoil=m and m["cl"], difference=m and rounded(change(m["cl"], t))))
    if r["part_of_check_6"] == "yes":
        check(6, f"NACA {s}, maximum lift", f"XFOIL {m['cl']:.2f}, tunnel {t:.2f}, {change(m['cl'], t):+.0f} %", "15 %", abs(change(m["cl"], t)) <= 15)

# From here on: compared after the runs. PLAN.md has no limits for these values.
# All four sections against the NACA tunnel, read from the original plots.
second = collections.defaultdict(list)
for r in rows("tunnel_all.csv"):
    second[r["section"], round(float(r["re_million"]) / 3) * 3, r["surface"]].append((float(r["cl"]), float(r["cd"])))
TESTS = [(3, "smooth"), (6, "smooth"), (9, "smooth"), (6, "rough")]


def test_polar(s, re, surface):
    """The XFOIL polar for a tunnel test."""
    if surface == "rough":
        return polar(s, 6, "tripped")
    return OWN["2412", {3: 3.1, 6: 5.7, 9: 8.9}[re]] if s == "2412" else polar(s, re)


res["second_reading"] = dict(points=sum(map(len, second.values())), sections=[], pairs=[])
for s in SECTIONS:
    for re, surface in TESTS:
        q, p = second[s, re, surface], test_polar(s, re, surface)
        d = [change(at_cl(p, cl), cd) for cl, cd in q if 0 <= cl < 0.7]
        e = [change(at_cl(p, cl), cd) for cl, cd in q if 0 <= cl <= 0.45]
        low, high = (0.6, 1.1) if surface == "smooth" else (0.7, 9)
        h = [change(at_cl(p, cl), cd) for cl, cd in q if low <= cl <= high and at_cl(p, cl)]
        res["second_reading"]["sections"].append(dict(section=s, re=re, surface=surface, points=len(q), drag_difference_mean=rounded(sum(d) / len(d)), drag_difference_from=rounded(min(d)), drag_difference_to=rounded(max(d)), at_cruise_lift=[rounded(min(e)), rounded(max(e))], at_high_lift=[rounded(min(h)), rounded(max(h))],
                                                      best_ld_tunnel=round(max(cl / cd for cl, cd in q)), best_ld_xfoil=round(best(p)[0])))
for lam, con in PAIRS:
    for re, surface in TESTS:
        a, b, c, d = test_polar(lam, re, surface), test_polar(con, re, surface), second[lam, re, surface], second[con, re, surface]
        lifts = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
        res["second_reading"]["pairs"].append(dict(laminar=lam, conventional=con, re=re, surface=surface, tunnel={f"{x:.1f}": rounded(change(between(c, x), between(d, x))) for x in lifts},
                                                   xfoil={f"{x:.1f}": rounded(change(at_cl(a, x), at_cl(b, x))) for x in lifts}))
        r = res["second_reading"]["pairs"][-1]
        print(f"{lam} against {con}, Reynolds {re} million, {surface}: drag at lift 0.3 tunnel {r['tunnel']['0.3']:+.0f} %, XFOIL {r['xfoil']['0.3']:+.0f} %")

# Similar pairs down to Reynolds 0.7 million, chosen from NACA TN 1945. NACA gives the drag of each section at its measured design lift, but not the lift.
# XFOIL's drag is taken at the design lift from theory: NACA's mean line 64 has 0.76 at 6 % camber, so the 4412 and 4415 have 0.51.
DESIGN = {"0012": 0, "64-012": 0, "4412": 0.51, "4415": 0.51, "64-412": 0.4, "63-415": 0.4}
res["design_lift"] = DESIGN
sim = {(r["section"], float(r["re_million"])): float(r["cd"]) for r in rows("similar_sections.csv")}


def similar(lift=DESIGN, ncrit=9):
    """Difference in drag for each pair and Reynolds number. Without a lift the lowest drag of each section is taken."""
    def cd(s, re):
        p = polar(s, re, "similar", ncrit)
        return at_cl(p, lift[s]) if lift else min(v[2] for v in branch(p))
    return [dict(laminar=a, conventional=b, re=re, tunnel=rounded(change(sim[a, re], sim[b, re])), xfoil=rounded(change(cd(a, re), cd(b, re))))
            for a, b in (("64-012", "0012"), ("64-412", "4412"), ("63-415", "4415")) for re in sorted({k[1] for k in sim})]


res["similar_pairs"] = similar()
gap = [r["xfoil"] - r["tunnel"] for r in res["similar_pairs"]]
print(f"similar pairs: XFOIL between {min(gap):+.1f} and {max(gap):+.1f} points from the measured difference in {len(gap)} comparisons")
d = [change(at_cl(polar(s, re, "similar"), DESIGN[s]), cd) for (s, re), cd in sim.items() if s in DESIGN]
res["similar_single_sections"] = dict(values=len(d), lowest=rounded(min(d)), highest=rounded(max(d)))
print(f"similar pairs, the drag itself: {min(d):+.0f} to {max(d):+.0f} % in {len(d)} values")
# The same comparison with another lift for the 4412 and 4415, with the lowest drag, and with Ncrit 11: first one change alone, then two together
res["similar_choices"] = {}
OTHER = (("lift 0.4", {**DESIGN, "4412": 0.4, "4415": 0.4}), ("lift 0.6", {**DESIGN, "4412": 0.6, "4415": 0.6}), ("lowest drag", None))
for name, lift, ncrit in [(k, v, 9) for k, v in OTHER] + [("Ncrit 11", DESIGN, 11)] + [(f"{k}, Ncrit 11", v, 11) for k, v in OTHER]:
    d = [(abs(r["xfoil"] - r["tunnel"]), r["re"]) for r in similar(lift, ncrit)]
    res["similar_choices"][name] = dict(largest_gap=rounded(max(d)[0]), at_re=max(d)[1], within_6_points=sum(x <= 6 for x, _ in d), largest_gap_from_6_million=rounded(max(x for x, re in d if re >= 6)))
    print(f"similar pairs, {name}: {res['similar_choices'][name]}")
# Transition fixed at 5 % of the chord, measured in flight (NACA 63(2)-215) and in the Wichita State tunnel (NACA 2412); clean wing in flight
for name, state in (("fixed_transition", "tripped"), ("flight_clean", "clean")):
    res[name] = [dict(section=r["section"], re=float(r["re_million"]), cl=float(r["cl"]), cd_measured=float(r["cd"]), difference=rounded(change(at_re(r["section"], float(r["re_million"]), float(r["cl"]), state), float(r["cd"]))))
                 for r in rows(f"{name}.csv") if 0.15 <= float(r["cl"]) < 0.7]
    d = [r["difference"] for r in res[name]]
    print(f"{name}: XFOIL against {len(d)} measured points at lift 0.15 to 0.7: {min(d):+.0f} to {max(d):+.0f} %, mean {sum(d) / len(d):+.0f} %")
# The wing in flight against the tunnel points of the NACA 63-215 at the same lift, between the two nearest Reynolds numbers
d = []
for r in rows("flight_clean.csv"):
    re, cl = float(r["re_million"]), float(r["cl"])
    if cl < 0.5:
        lo, hi = (3, 6) if re < 6 else (6, 9)
        a, b = (between(second["63-215", n, "smooth"], cl) for n in (lo, hi))
        d.append(change(float(r["cd"]), a + (b - a) * min(math.log(re / lo) / math.log(hi / lo), 1)))
res["flight_against_tunnel"] = dict(points=len(d), mean=rounded(sum(d) / len(d)), lowest=rounded(min(d)), highest=rounded(max(d)))
print(f"wing in flight against the tunnel at lift below 0.5: {min(d):+.0f} to {max(d):+.0f} %, mean {sum(d) / len(d):+.1f} % ({len(d)} points)")
for r in res["panels"]:
    r["best_ld"] = rounded(r["best_ld"], 1)
(D / "results.json").write_text(json.dumps(res, indent=1) + "\n", encoding="ascii", newline="\n")
