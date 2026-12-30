"""Make the shape files that XFOIL reads: one loop from the trailing edge over the upper side and the nose back.

usage: shapes.py <folder for the loops> [folder with 63-series files of the UIUC airfoil database]

NACA 2412 and 2415 are calculated from NACA's definition: the thickness is set square to the mean line.
XFOIL's built-in generator sets it straight up, which moves the nose by up to 0.0016 of the chord.
The "sharp" versions close the trailing edge (last coefficient 0.1036 in place of 0.1015).
The 63-series loops are the 51 points of the NACA table as the UIUC database has them. They end sharp; the "blunt" versions
end as thick as the four-digit section of the same thickness (opened in proportion to the distance from the nose).

For the comparison with NACA's tests of similar sections: 0012, 4412 and 4415 from the definition, 64(1)-012 from the table
in NACA Report 824, 64(1)-412 with the same thickness and 63(2)-415 with the thickness of the 63(2)-215, both on NACA's mean line a = 1.0.
"""
import math
import pathlib
import sys

# NACA 64(1)-012: distance from the nose and half the thickness, in percent of the chord (Report 824)
T64012 = ((0, 0), (0.5, 0.978), (0.75, 1.179), (1.25, 1.490), (2.5, 2.035), (5, 2.810), (7.5, 3.394), (10, 3.871), (15, 4.620), (20, 5.173), (25, 5.576), (30, 5.844), (35, 5.978),
          (40, 5.981), (45, 5.798), (50, 5.480), (55, 5.056), (60, 4.548), (65, 3.974), (70, 3.350), (75, 2.695), (80, 2.029), (85, 1.382), (90, 0.786), (95, 0.288), (100, 0))


def four_digit(name, sharp=False, n=100):
    m, p, t = int(name[0]) / 100, int(name[1]) / 10, int(name[2:]) / 100
    last = 0.1036 if sharp else 0.1015
    up, lo = [], []
    for i in range(n + 1):
        x = (1 - math.cos(math.pi * i / n)) / 2
        y = 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - last * x ** 4)
        q = p if x < p else 1 - p
        mean = m / q ** 2 * ((0 if x < p else 1 - 2 * p) + 2 * p * x - x * x)
        a = math.atan(2 * m / q ** 2 * (p - x))
        up.append((x - y * math.sin(a), mean + y * math.cos(a)))
        lo.append((x + y * math.sin(a), mean - y * math.cos(a)))
    return up[::-1] + lo[1:]


def on_mean_line(thickness, lift):
    """Set a thickness (distance from the nose, half the thickness) square to NACA's mean line a = 1.0 for a design lift."""
    up, lo = [], []
    for x, y in thickness:
        mean = a = 0
        if 0 < x < 1:
            mean = -lift / (4 * math.pi) * ((1 - x) * math.log(1 - x) + x * math.log(x))
            a = math.atan(lift / (4 * math.pi) * math.log((1 - x) / x))
        up.append((x - y * math.sin(a), mean + y * math.cos(a)))
        lo.append((x + y * math.sin(a), mean - y * math.cos(a)))
    return up[::-1] + lo[1:]


def read(path):
    """Return the name and the upper and lower side of a UIUC file, both from the nose to the trailing edge."""
    lines = [l.split() for l in path.read_text(encoding="latin-1").splitlines()]
    rows = [tuple(map(float, l[:2])) for l in lines[1:] if len(l) >= 2]
    if rows[0][0] > 1.5:                      # number of points first, then each side from the nose
        n = int(rows[0][0])
        return " ".join(lines[0]), rows[1:n + 1], rows[n + 1:]
    nose = min(range(len(rows)), key=lambda i: rows[i][0])
    return " ".join(lines[0]), rows[nose::-1], rows[nose:]


def opened(side, half):
    return [(x, y + half * x) for x, y in side]


def at(side, x):
    for (a, b), (c, d) in zip(side, side[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return side[-1][1]


def write(path, name, loop):
    path.write_text(name + "\n" + "".join(f"{x:9.6f} {y:10.6f}\n" for x, y in loop), encoding="ascii", newline="\n")


def main(dst, src=None):
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("2412", "2415"):
        write(dst / f"n{name}.dat", f"NACA {name}", four_digit(name))
        write(dst / f"n{name}_sharp.dat", f"NACA {name} with a sharp trailing edge", four_digit(name, True))
    for path in sorted(src.glob("n63*.dat")) if src else []:
        name, up, lo = read(path)
        write(dst / path.name, name, up[::-1] + lo[1:])
    for name in ("0012", "4412", "4415"):
        write(dst / f"n{name}.dat", f"NACA {name}", four_digit(name))
    thin = [(x / 100, y / 100) for x, y in T64012]
    write(dst / "n64012.dat", "NACA 64(1)-012", on_mean_line(thin, 0))
    write(dst / "n64412.dat", "NACA 64(1)-412", on_mean_line(thin, 0.4))
    _, up, lo = read(dst / "n63215.dat")
    write(dst / "n63415.dat", "NACA 63(2)-415", on_mean_line([((a + c) / 2, math.hypot(a - c, b - d) / 2) for (a, b), (c, d) in zip(up, lo)], 0.4))
    for path in (dst / "n63212.dat", dst / "n63215.dat"):
        name, up, lo = read(path)
        half = 5 * int(path.stem[-2:]) / 100 * 0.0021                  # half the trailing edge of a four-digit section
        write(dst / f"{path.stem}_blunt.dat", f"{name} with a blunt trailing edge", opened(up, half)[::-1] + opened(lo, -half)[1:])
    for path in sorted(dst.glob("*.dat")):
        name, up, lo = read(path)
        xs = [i / 200 for i in range(1, 200)]
        t = max((at(up, x) - at(lo, x), x) for x in xs)
        c = max(((at(up, x) + at(lo, x)) / 2, x) for x in xs)
        print(f"{path.name}: {name}, {len(up) + len(lo) - 1} points, thickness {100 * t[0]:.2f} % at {100 * t[1]:.0f} %, camber {100 * c[0]:.2f} % at {100 * c[1]:.0f} %, trailing edge {abs(100 * (up[-1][1] - lo[-1][1])):.2f} %")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None)
