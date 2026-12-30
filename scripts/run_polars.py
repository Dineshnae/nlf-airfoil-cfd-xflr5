"""Run every polar of PLAN.md with XFOIL and collect the points.

usage: run_polars.py <xfoil binary> <data folder> [--jobs 4] [--preload nofpe.so] [--only main,tripped]

One XFOIL process makes one polar, sweeping from 0 degrees down and then up (try 1). If the lift still
rises at the last converged angle, a second sweep starts fresh at 8 degrees (try 2). Points that are still
missing are tried one by one, coming from the next converged point in steps of 0.1 degrees (try 3); beyond
the last converged point this search ends after two failures in a row. What is missing then is written to
missing.csv. The polar files of all tries stay in data/polars, all points together in data/points.csv.
"""
import argparse
import concurrent.futures as cf
import csv
import os
import pathlib
import subprocess
import tempfile
import time

SECTIONS = {"2412": "n2412.dat", "2415": "n2415.dat", "63-212": "n63212.dat", "63-215": "n63215.dat"}
SHARP = {"2412": "n2412_sharp.dat", "2415": "n2415_sharp.dat"}      # trailing edge closed, like the 63 series
BLUNT = {"63-212": "n63212_blunt.dat", "63-215": "n63215_blunt.dat"}  # trailing edge as thick as the four-digit section's
SIMILAR = {"0012": "n0012.dat", "64-012": "n64012.dat", "4412": "n4412.dat", "64-412": "n64412.dat", "4415": "n4415.dat", "63-415": "n63415.dat"}
RE = [0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 9]           # million
STEP, LOW, HIGH, AGAIN_FROM, PANELS = 0.25, -5.0, 20.0, 8.0, 200
FIRST, SINGLE = 20, 4                                # seconds for a sweep and for a single point; XFOIL can loop for ever beyond stall
WANT = [round(LOW + i * STEP, 3) for i in range(int((HIGH - LOW) / STEP) + 1)]


def cases():
    """set, section, Reynolds number in millions, Ncrit, transition fixed at, panels"""
    for s in SECTIONS:
        for re in RE:
            yield "main", s, re, 9, 1.0, PANELS
            yield "tripped", s, re, 9, 0.05, PANELS
        for re in (1, 3, 6):
            for n in (5, 11, 13):
                yield "air", s, re, n, 1.0, PANELS
    for s in ("2412", "63-215"):
        for re in (1, 6):
            for p in (120, 160, 240, 280):
                yield "panels", s, re, 9, 1.0, p
    for re in (3.1, 5.7, 8.9):
        yield "tunnel", "2412", re, 9, 1.0, PANELS
    for s in SHARP:
        for re in RE:
            yield "sharp", s, re, 9, 1.0, PANELS
    for s in BLUNT:
        for re in (1, 3, 6, 9):
            yield "blunt", s, re, 9, 1.0, PANELS
    for s in SIMILAR:                                # three pairs of equal thickness chosen from NACA TN 1945, at its Reynolds numbers
        for re in (0.7, 1, 1.5, 2, 3, 6, 9):
            for n in (9, 11):
                yield "similar", s, re, n, 1.0, PANELS


def head(re, ncrit, xtr, panels):
    return ["PLOP", "G F", "", "LOAD shape.dat", "PPAR", f"N {panels}", "", "", "OPER", f"VISC {re * 1e6:.0f}", "ITER 100",
            "VPAR", f"N {ncrit}", f"XTR {xtr} {xtr}", ""]


def xfoil(exe, preload, lines, shape, timeout):
    """Run one list of commands in an own folder and return the text of the polar file it wrote."""
    with tempfile.TemporaryDirectory(prefix="xf_") as d:
        d = pathlib.Path(d)
        (d / "shape.dat").write_text(shape, encoding="ascii")
        env = dict(os.environ, **({"LD_PRELOAD": preload} if preload else {}))
        try:
            subprocess.run([exe], input="\n".join(lines + ["", "QUIT", ""]), text=True, cwd=d, env=env, timeout=timeout,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            pass
        f = d / "polar.txt"
        return f.read_text(encoding="latin-1") if f.exists() else ""


def points(text):
    """angle: lift, drag, pressure drag, moment, transition on the upper and on the lower side"""
    out = {}
    for line in text.splitlines():
        f = line.split()
        if len(f) >= 7:
            try:
                v = [float(x) for x in f[:7]]
            except ValueError:
                continue
            if 0.0005 < v[2] < 0.5 and abs(v[1]) < 3:
                out[round(v[0], 3)] = v[1:]
    return out


def polar(job):
    (kind, s, re, ncrit, xtr, panels), exe, preload, shapes = job
    shape = (shapes / {"sharp": SHARP, "blunt": BLUNT, "similar": SIMILAR}.get(kind, SECTIONS)[s]).read_text(encoding="ascii")
    h = head(re, ncrit, xtr, panels)
    t = time.perf_counter()
    text = xfoil(exe, preload, h + ["PACC", "polar.txt", "", f"ASEQ 0 {LOW} {-STEP}", "INIT", f"ASEQ {STEP} {HIGH} {STEP}", "PACC"], shape, FIRST)
    seconds = time.perf_counter() - t
    raw, got = [text], {a: (1, p) for a, p in points(text).items()}
    if got and max(got) < HIGH and got[max(got)][1][0] >= max(p[0] for _, p in got.values()):
        text = xfoil(exe, preload, h + ["PACC", "polar.txt", "", f"ASEQ {AGAIN_FROM} {HIGH} {STEP}", "PACC"], shape, FIRST)
        raw.append(text)
        got.update({a: (2, p) for a, p in points(text).items() if a not in got})

    def single(a, side):
        """One more try for the angle a, coming from the next converged point below (-1) or above (+1)."""
        near = [b for b in got if (b < a if side < 0 else b > a) and abs(b - a) <= 1.5]
        if not near:
            return False
        b = max(near) if side < 0 else min(near)
        step = 0.1 if a > b else -0.1
        walk = [f"ALFA {b}"] + [f"ALFA {b + step * i:.3f}" for i in range(1, int(abs(a - b) / 0.1 + 0.999))]
        text = xfoil(exe, preload, h + walk + ["PACC", "polar.txt", "", f"ALFA {a}", "PACC"], shape, SINGLE)
        new = {x: (3, p) for x, p in points(text).items() if x == a}
        if new:
            raw.append(text)
            got.update(new)
        return a in got

    if got:
        low, high = min(got), max(got)
        for a in [a for a in WANT if low < a < high and a not in got]:      # gaps
            single(a, -1) or single(a, 1)
        for a in [a for a in WANT if a > high]:                             # beyond the last point: stop after two failures in a row
            if not single(a, -1) and round(a - STEP, 3) not in got:
                break
        for a in [a for a in reversed(WANT) if a < low]:
            if not single(a, 1) and round(a + STEP, 3) not in got:
                break
    return (kind, s, re, ncrit, xtr, panels), raw, got, seconds, [a for a in WANT if a not in got]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exe"), ap.add_argument("data", type=pathlib.Path)
    ap.add_argument("--jobs", type=int, default=4), ap.add_argument("--preload", default="")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    rawdir = a.data / "polars"
    rawdir.mkdir(parents=True, exist_ok=True)
    jobs = [(c, a.exe, a.preload, a.data / "shapes") for c in cases() if not a.only or c[0] in a.only.split(",")]
    rows, missing, runs = [], [], []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for case, raw, got, seconds, gone in ex.map(polar, jobs):
            kind, s, re, ncrit, xtr, panels = case
            tag = f"{kind}_{s}_re{re:g}_n{ncrit}_x{xtr:g}_p{panels}"
            (rawdir / f"{tag}.txt").write_text("".join(raw), encoding="ascii", errors="replace", newline="\n")
            rows += [[*case, al, *got[al][1], got[al][0]] for al in sorted(got)]
            missing += [[*case, al] for al in gone]
            tries = [sum(1 for t, _ in got.values() if t == n) for n in (1, 2, 3)]
            runs.append([*case, *tries, len(gone), round(seconds, 2)])
    keys = ["set", "section", "re_million", "ncrit", "transition_fixed_at", "panels"]
    for name, titles, body in (("points", keys + ["alpha", "cl", "cd", "cdp", "cm", "xtr_top", "xtr_bottom", "try"], rows),
                               ("missing", keys + ["alpha"], missing),
                               ("runs", keys + ["points_try_1", "points_try_2", "points_try_3", "missing", "seconds_try_1"], runs)):
        if a.only and (a.data / f"{name}.csv").exists():                    # keep the stored rows of the other sets
            stored = csv.reader((a.data / f"{name}.csv").read_text(encoding="ascii").splitlines()[1:])
            body = [r for r in stored if r[0] not in a.only.split(",")] + body
        with open(a.data / f"{name}.csv", "w", newline="", encoding="ascii") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(titles), w.writerows(body)
    print(f"{len(runs)} polars, {len(rows)} points, {len(missing)} missing, {sum(r[-1] for r in runs):.0f} s of solver time in the first sweeps")


if __name__ == "__main__":
    main()
