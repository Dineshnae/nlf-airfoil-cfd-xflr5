"""What the section saves on a wing and on a light aircraft: lifting-line theory with the section data.

usage: wing.py <data folder>      writes wing.json

The wing of the first version: rectangular, span 12 m, aspect ratio 8, chord 1.5 m. The aircraft around it is an
assumption: 750 kg, sea level, and a drag coefficient of 0.020 for everything that is not the wing.
The Reynolds number follows the speed. Between two Reynolds numbers the polars are interpolated.
"""
import csv
import json
import math
import pathlib
import sys

SPAN, AR, MASS, RHO, NU, REST = 12.0, 8.0, 750.0, 1.225, 1.46e-5, 0.020
CHORD, AREA, PI = SPAN / AR, SPAN * SPAN / AR, math.pi
PAIRS = (("63-212", "2412"), ("63-215", "2415"))


def solve(a, b):
    n = len(b)
    m = [r[:] + [b[i]] for i, r in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        for k in range(i + 1, n):
            f = m[k][i] / m[i][i]
            if f:
                for j in range(i, n + 1):
                    m[k][j] -= f * m[i][j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def lifting_line(alpha, slope, zero, chord, n=60):
    """Prandtl's equation for a symmetric load. Angles in radians, slope per radian, chord(theta) over span.
    Returns lift coefficient, induced drag coefficient, the control points and the local lift there."""
    th = [(i + 1) * PI / 2 / n for i in range(n)]
    k = [2 * j + 1 for j in range(n)]
    mu = [slope * chord(t) / 4 for t in th]
    c = solve([[math.sin(j * t) * (m * j + math.sin(t)) for j in k] for t, m in zip(th, mu)], [m * (alpha - zero) * math.sin(t) for t, m in zip(th, mu)])
    steps = [(i + 0.5) * PI / 2000 for i in range(2000)]
    ar = 1 / (sum(chord(t) * math.sin(t) for t in steps) * PI / 2000 / 2)       # one over the mean chord
    return c[0] * PI * ar, PI * ar * sum(j * x * x for j, x in zip(k, c)), th, [4 * sum(x * math.sin(j * t) for j, x in zip(k, c)) / chord(t) for t in th]


def line(points):
    """Straight lines through (lift, drag)."""
    q = sorted(points)

    def f(x):
        for (a, b), (c, d) in zip(q, q[1:]):
            if a <= x <= c:
                return b + (d - b) * (x - a) / (c - a)
        raise ValueError(f"no drag for a lift of {x:.3f}")
    return f


def main():
    d = pathlib.Path(sys.argv[1])
    polars = {}
    for r in csv.DictReader(open(d / "points.csv", encoding="ascii")):
        if r["set"] in ("main", "tripped"):
            polars.setdefault((r["set"], r["section"], float(r["re_million"])), {})[float(r["alpha"])] = (float(r["cl"]), float(r["cd"]))
    grid = sorted({k[2] for k in polars})

    def section(name, state, re):
        """Slope, angle of zero lift and drag over lift at a Reynolds number between two calculated ones."""
        lo = max(x for x in grid if x <= re)
        hi = min(x for x in grid if x >= re)
        f = 0 if lo == hi else math.log(re / lo) / math.log(hi / lo)
        a, b = polars[state, name, lo], polars[state, name, hi]
        p = [(x, *(u + f * (v - u) for u, v in zip(a[x], b[x]))) for x in sorted(set(a) & set(b)) if -5 <= x <= 12]
        fit = [q for q in p if -2 <= q[0] <= 4]
        sx, sy = (sum(q[i] for q in fit) / len(fit) for i in (0, 1))
        s = sum((q[0] - sx) * (q[1] - sy) for q in fit) / sum((q[0] - sx) ** 2 for q in fit)
        return s * 180 / PI, math.radians(sx - sy / s), line([(q[1], q[2]) for q in p])

    def wing(cl, slope, zero, cd):
        """Induced and section drag of the rectangular wing at a lift coefficient."""
        a, b = (lifting_line(zero + x, slope, zero, lambda t: 1 / AR)[0] for x in (0.05, 0.10))
        got, induced, th, local = lifting_line(zero + 0.05 + 0.05 * (cl - a) / (b - a), slope, zero, lambda t: 1 / AR)
        assert abs(got - cl) < 1e-6
        w = [math.sin(t) for t in th[:-1]] + [0.5]                     # trapezoid rule over the half span
        return induced, sum(cd(c) * s for c, s in zip(local, w)) / sum(w)

    out = {}
    # the exact solution for an elliptic wing with the slope 2 pi
    cl, cdi, _, _ = lifting_line(math.radians(5), 2 * PI, 0.0, lambda t: 4 / (PI * AR) * math.sin(t))
    exact = 2 * PI / (1 + 2 / AR) * math.radians(5)
    out["check_elliptic"] = dict(cl=round(cl, 5), exact_cl=round(exact, 5), cdi=round(cdi, 6), exact_cdi=round(exact ** 2 / (PI * AR), 6))
    out["assumptions"] = dict(span_m=SPAN, aspect_ratio=AR, chord_m=CHORD, mass_kg=MASS, rest_cd=REST)

    tunnel = {}
    for r in csv.DictReader(open(d / "compare" / "tunnel_all.csv", encoding="ascii")):
        tunnel.setdefault((r["surface"], r["section"], float(r["re_million"])), []).append((float(r["cl"]), float(r["cd"])))

    def measured_drag(surface, name, re):
        """Drag over lift from the tunnel points, between the two nearest Reynolds numbers of the tests."""
        g = sorted(k[2] for k in tunnel if k[:2] == (surface, name))
        lo, hi = max([x for x in g if x <= re], default=g[0]), min([x for x in g if x >= re], default=g[-1])
        f = 0 if lo == hi else math.log(re / lo) / math.log(hi / lo)
        a, b = line(tunnel[surface, name, lo]), line(tunnel[surface, name, hi])
        return lambda x: a(x) + f * (b(x) - a(x))

    def compare(speed, state, rest=REST, measured=None):
        cl = MASS * 9.81 / (RHO / 2 * speed ** 2 * AREA)
        re = speed * CHORD / NU / 1e6
        row = dict(speed_m_s=speed, cl=round(cl, 4), re_million=round(re, 2), rest_cd=rest, state=state if measured is None else f"measured, {measured}")
        for lam, con in PAIRS:
            total = []
            for s in (lam, con):
                slope, zero, cd = section(s, state, re)
                total.append(wing(cl, slope, zero, cd if measured is None else measured_drag(measured, s, re)))
            (i1, p1), (i2, p2) = total
            row[f"{lam} against {con}"] = dict(section=round(100 * (p1 / p2 - 1), 4), wing=round(100 * ((i1 + p1) / (i2 + p2) - 1), 4), aircraft=round(100 * ((i1 + p1 + rest) / (i2 + p2 + rest) - 1), 4),
                                               drag=[[round(i1, 5), round(p1, 5)], [round(i2, 5), round(p2, 5)]])
        print(row)
        return row

    out["speed"] = [compare(v, state) for state in ("main", "tripped") for v in (40, 50, 60, 70)]
    out["rest"] = [compare(50, "main", rest) for rest in (0.012, 0.020, 0.030)]
    out["measured"] = [compare(v, "main", measured="smooth") for v in (40, 50, 60, 70)] + [compare(50, "tripped", measured="rough")]
    (d / "wing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii", newline="\n")
    print("elliptic wing:", out["check_elliptic"])


if __name__ == "__main__":
    main()
