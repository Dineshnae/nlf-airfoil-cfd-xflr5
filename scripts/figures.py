"""The figures of the study, drawn from the data files. Needs matplotlib.

usage: figures.py <data folder> <folder for the pictures>
"""
import csv
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

D, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
# blue: four-digit section, orange: 63 series; violet and green: the two thicknesses
BLUE, ORANGE, VIOLET, GREEN, INK, SOFT, GRID = "#257de0", "#f47230", "#6a4ce2", "#008a17", "#191919", "#666666", "#e4e4e4"
DASH = (0, (4, 2.5))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "svg.fonttype": "path"})
points = list(csv.DictReader(open(D / "points.csv", encoding="ascii")))
measured = [(r["section"], float(r["re_million"]), r["surface"], float(r["cl"]), float(r["cd"])) for r in csv.DictReader(open(D / "compare" / "tunnel_all.csv", encoding="ascii"))]
res = json.loads((D / "results.json").read_text())


def polar(kind, s, re, ncrit=9):
    """Points from the lowest angle up to the first maximum of lift."""
    p = sorted((float(r["alpha"]), float(r["cl"]), float(r["cd"])) for r in points if r["set"] == kind and r["section"] == s and float(r["re_million"]) == re and int(r["ncrit"]) == ncrit and r["panels"] == "200")
    out, top = [], -9
    for q in p:
        if q[1] < top - 0.02:
            break
        top = max(top, q[1])
        out.append(q)
    return out


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg"), fig.savefig(OUT / f"{name}.png", dpi=160)
    plt.close(fig)


def sample(**k):
    return Line2D([], [], **k)


# 1. what the laminar section saves at a lift coefficient of 0.3, XFOIL and wind tunnel
fig, ax = plt.subplots(figsize=(8.2, 4.6), layout="constrained")
for lam, con, c, shift in (("63-212", "2412", GREEN, 0.975), ("63-215", "2415", VIOLET, 1.025)):
    for state, ls in (("clean", "-"), ("tripped", DASH)):
        q = [(r["re"], r["cd_change"]["0.3"]) for r in res["pairs"] if (r["laminar"], r["conventional"], r["state"]) == (lam, con, state)]
        ax.plot(*zip(*q), color=c, lw=2, ls=ls)
    for surface, face in (("smooth", c), ("rough", "white")):
        q = [(r["re"] * shift, r["tunnel"]["0.3"]) for r in res["second_reading"]["pairs"] if (r["laminar"], r["surface"]) == (lam, surface)]
        ax.plot(*zip(*q), ls="", marker="D", ms=8, mfc=face, mec="white" if surface == "smooth" else c, mew=1.2 if surface == "smooth" else 1.8, zorder=4)
for lam, c, face in (("64-012", GREEN, "white"), ("64-412", GREEN, GREEN), ("63-415", VIOLET, VIOLET)):      # similar pairs, only where the pairs themselves were not measured
    q = [(r["re"], r["tunnel"]) for r in res["similar_pairs"] if r["laminar"] == lam and r["re"] < 3]
    ax.plot(*zip(*q), ls="", marker="^", ms=8, mfc=face, mec=c if face == "white" else "white", mew=1.5 if face == "white" else 1.2, zorder=4)
ax.axhline(0, color="#888888", lw=1)
ax.set_xscale("log")
ax.set_xticks([0.5, 1, 2, 3, 6, 9], ["0.5", "1", "2", "3", "6", "9"])
ax.minorticks_off()
ax.set(ylim=(-32, 15), xlabel="Reynolds number, in millions", ylabel="Drag of the laminar section, difference in %")
fig.legend(handles=[sample(color=GREEN, lw=2, label="12 % thick: 63-212 against 2412"), sample(color=VIOLET, lw=2, label="15 % thick: 63-215 against 2415"),
                    sample(color=SOFT, lw=2, label="XFOIL, free transition"), sample(color=SOFT, lw=2, ls=DASH, label="XFOIL, transition fixed at 5 %"),
                    sample(color=SOFT, ls="", marker="D", ms=8, label="Wind tunnel, smooth"), sample(color=SOFT, ls="", marker="D", ms=7, mfc="white", mew=1.8, label="Wind tunnel, rough nose"),
                    sample(color=SOFT, ls="", marker="^", ms=8, label="Wind tunnel, similar pairs"), sample(color=SOFT, ls="", marker="^", ms=7, mfc="white", mew=1.5, label="Similar pair without camber")],
           frameon=False, labelcolor=INK, handlelength=2.4, fontsize=9.6, loc="outside upper left", ncols=3, columnspacing=1.2)
save(fig, "saving_over_reynolds")

# 2. why: drag over lift at Reynolds 6 million, both thicknesses, XFOIL and wind tunnel
fig, axes = plt.subplots(1, 2, figsize=(9.6, 5.0), layout="constrained", sharey=True)
for ax, con, lam, title in ((axes[0], "2412", "63-212", "12 % thick"), (axes[1], "2415", "63-215", "15 % thick")):
    for s, c, m in ((con, BLUE, "o"), (lam, ORANGE, "s")):
        for kind, surface, ls in (("main", "smooth", "-"), ("tripped", "rough", DASH)):
            p = polar(kind, s, 6.0)
            ax.plot([q[1] for q in p], [q[2] * 1e4 for q in p], color=c, lw=2, ls=ls)
            q = [(cl, cd * 1e4) for sec, re, surf, cl, cd in measured if sec == s and surf == surface and 5 < re < 7]
            ax.plot(*zip(*q), ls="", marker=m, ms=6.5, mfc=c if surface == "smooth" else "white", mec="white" if surface == "smooth" else c, mew=0.9 if surface == "smooth" else 1.5, zorder=4)
    ax.set(xlim=(-0.33, 1.2), ylim=(0, 178), xlabel="Lift coefficient")
    ax.set_title(title, loc="left", fontsize=11.5, color=INK)
    ax.legend(handles=[sample(color=BLUE, lw=2, marker="o", ms=6, mec="white", label=f"NACA {con}"), sample(color=ORANGE, lw=2, marker="s", ms=6, mec="white", label=f"NACA {lam}")],
              frameon=False, labelcolor=INK, handlelength=3, fontsize=10, loc="upper left")
axes[0].set_ylabel("Drag coefficient, in counts (0.0001)")
fig.legend(handles=[sample(color=SOFT, lw=2, label="XFOIL, free transition"), sample(color=SOFT, ls="", marker="o", ms=7, label="Wind tunnel, smooth"),
                    sample(color=SOFT, lw=2, ls=DASH, label="XFOIL, transition fixed at 5 %"), sample(color=SOFT, ls="", marker="o", ms=6.5, mfc="white", mew=1.6, label="Wind tunnel, rough nose")],
           frameon=False, labelcolor=INK, handlelength=2.6, fontsize=10, loc="outside lower center", ncols=4)
save(fig, "polars_re6")

# 3. lift-to-drag ratio at Reynolds 1 million, with the two peaks of the first version
fig, ax = plt.subplots(figsize=(7.6, 4.4), layout="constrained")
for s, c in (("2412", BLUE), ("63-215", ORANGE)):
    p = [q for q in polar("main", s, 1.0) if -2 <= q[0] <= 14]
    ax.plot([q[0] for q in p], [q[1] / q[2] for q in p], color=c, lw=2, label=f"NACA {s}, this study")
for r in csv.DictReader(open(D / "compare" / "first_version.csv", encoding="ascii")):
    ax.plot([float(r["alpha_of_best_ld"])], [float(r["best_ld"])], ls="", marker="X", ms=10, color=BLUE if r["section"] == "2412" else ORANGE, mec="white", mew=1, label=f"NACA {r['section']}, first version")
ax.set(xlabel="Angle of attack, in degrees", ylabel="Lift-to-drag ratio")
ax.legend(frameon=False, labelcolor=INK, handlelength=3, loc="lower right")
save(fig, "first_version")
print("figures:", ", ".join(sorted(p.name for p in OUT.glob("*.png"))))
