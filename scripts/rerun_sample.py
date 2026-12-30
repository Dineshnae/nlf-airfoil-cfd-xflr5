"""Run four polars again with the XFOIL on this machine and compare them with the stored points.

usage: rerun_sample.py <xfoil binary> <data folder> [--preload nofpe.so]
Ends with an error if the drag at any common angle from -2 to 8 degrees differs by more than 2 %.
"""
import argparse
import csv
import pathlib
import sys

import run_polars as rp

SAMPLE = [("main", "2412", 1, 9, 1.0, 200), ("main", "63-215", 1, 9, 1.0, 200), ("main", "2415", 6, 9, 1.0, 200), ("main", "63-215", 6, 9, 1.0, 200)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exe"), ap.add_argument("data", type=pathlib.Path), ap.add_argument("--preload", default="")
    a = ap.parse_args()
    stored = {}
    with open(a.data / "points.csv", encoding="ascii") as f:
        for r in csv.DictReader(f):
            stored.setdefault((r["set"], r["section"], float(r["re_million"])), {})[float(r["alpha"])] = float(r["cd"])
    worst = 0
    for case in SAMPLE:
        _, _, got, seconds, _ = rp.polar((case, a.exe, a.preload, a.data / "shapes"))
        drag = {x: p[1] for x, (_, p) in got.items()}
        old = stored[case[0], case[1], float(case[2])]
        d = [(abs(drag[x] / old[x] - 1) * 100, x) for x in drag if x in old and -2 <= x <= 8]
        if len(d) < 30:
            sys.exit(f"NACA {case[1]}, Reynolds {case[2]} million: only {len(d)} common points")
        worst = max(worst, max(d)[0])
        print(f"NACA {case[1]}, Reynolds {case[2]} million: {len(d)} points, largest difference in drag {max(d)[0]:.2f} % at {max(d)[1]} degrees, {seconds:.1f} s")
    if worst > 2:
        sys.exit("The drag differs by more than 2 % from the stored points.")


if __name__ == "__main__":
    main()
