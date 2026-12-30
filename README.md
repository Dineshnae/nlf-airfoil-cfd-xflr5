# Does a laminar-flow airfoil save drag?

**XFOIL study: the NACA 63 series, designed for laminar flow, against ordinary NACA four-digit sections of the same thickness, compared with NACA wind-tunnel data**

`XFOIL 6.99` · `Python` · `lifting-line theory`

Yes, if the wing is clean and fast enough. At cruise lift the 63-series section then has about a fifth less drag. For a whole light aircraft at 50 m/s that is 4 to 6 % less drag in the example below. With a rough nose most of it is gone.

- **Reynolds 6 million, lift coefficient 0.3:** XFOIL gives a 63-series section 21 to 22 % less drag than a four-digit section of the same thickness. The NACA wind tunnel measured 29 % less for 12 % thickness and 20 % less for 15 %.
- **Rough nose:** only 4 to 6 % less drag is left for the section.
- **Reynolds 1 million, lift coefficient 0.3:** XFOIL shows no clear gain, +3 % and −3 %. Three similar pairs from NACA's tests, at their design lift: no gain for the pair without camber, 8 and 17 % less drag for the two pairs with camber. XFOIL agrees with these tests to within 6 points; with another lift or with quieter air (Ncrit 11 instead of 9) the gap is up to 13 points.
- **Best lift-to-drag ratio:** no clear gain. In the wind tunnel all four sections lie within 4 % of each other at Reynolds 6 and 9 million; at 3 million the laminar section is 8 % better at 12 % thickness and 8 % worse at 15 %.
- **How sure:** five of the six limits set before the runs were met. The missed one: the drag of a single section comes out 13 to 20 % too low, the limit was 15 %. The difference between two sections at lift 0.3 agrees with the tunnel to within 8 points.

![Difference in drag at a lift coefficient of 0.3 over the Reynolds number, XFOIL and wind tunnel, for 12 and 15 % thickness](figures/saving_over_reynolds.png)
*Below zero the laminar section is better. Lift coefficient 0.3. The triangles are other sections: three similar pairs at their measured design lift, drawn below 3 million only. Do not compare them with the lines; XFOIL's values for them are in the second table. The diamonds are moved slightly sideways so that they do not cover each other.*

[Report (PDF)](laminar_airfoil_report.pdf) · [Plan with the limits, written before the runs](PLAN.md) · [All 23,687 points](data/points.csv) · [226 points read from NACA's plots](data/compare/tunnel_all.csv) · [How it was made](#how-it-was-made)

> **Correction, 29 December 2026.** The first version of this study (May 2026) gave the NACA 63-215 a 44 % better lift-to-drag ratio and 42 % less drag than the NACA 2412. Both are wrong. At the same Reynolds number of 1 million its best ratio is 4 % lower, and at 4 degrees both sections have the same drag. The study has been run again from the beginning. [What was wrong](#what-was-wrong-in-the-first-version)

## Results

**Settings.** XFOIL 6.99, incompressible flow, 200 panels, free transition with Ncrit 9, angles from −5 to 20 degrees in steps of 0.25, Reynolds numbers from 0.5 to 9 million. For the rough nose the same runs with the transition fixed at 5 % of the chord.

Drag of the 63-series section against the four-digit section at a lift coefficient of 0.3:

| Reynolds number | 12 % thick, XFOIL | 12 % thick, measured | 15 % thick, XFOIL | 15 % thick, measured |
|---|---|---|---|---|
| 1 million | +3 % | not measured | −3 % | not measured |
| 3 million | −16 % | −24 % | −17 % | −13 % |
| 6 million | −21 % | −29 % | −22 % | −20 % |
| 9 million | −21 % | −25 % | −23 % | −25 % |
| 6 million, rough nose | −4 % | −6 % | −4 % | −4 % |

NACA Report 824 has the 2412 at Reynolds 3.1, 5.7 and 8.9 million, and none of the four sections below 3 million. NACA Technical Note 1945 has 15 other sections down to 0.7 million and plots the drag of each at its measured design lift. The note forms no pairs; this study chose three pairs of equal thickness. Only the 63(2)-415 is of the 63 series. Drag of the laminar section against the four-digit section in %, measured / XFOIL:

| Reynolds number | 64(1)-012 against 0012 | 64(1)-412 against 4412 | 63(2)-415 against 4415 |
|---|---|---|---|
| 0.7 million | +7 / +10 | −3 / 0 | −4 / −5 |
| 1 million | +1 / +3 | −8 / −11 | −17 / −13 |
| 1.5 million | −11 / −5 | −19 / −20 | −18 / −19 |
| 2 million | −15 / −10 | −21 / −23 | −19 / −21 |
| 3 million | −14 / −16 | −26 / −26 | −24 / −24 |
| 6 million | −21 / −23 | −26 / −27 | −22 / −26 |
| 9 million | −25 / −26 | −26 / −26 | −25 / −25 |

XFOIL is within 6 points of the measured difference in all 21 comparisons, with Ncrit 9 and the design lift from theory. With another lift or with Ncrit 11 the largest gap is 8 to 13 points, always below Reynolds 6 million ([Limits](#limits)). The drag itself comes out 7 to 17 % too low for all six sections.

In XFOIL the 12 % pair of this study behaves like the first pair, the one without camber: at 1 million the NACA 2412 itself keeps the flow laminar as far back as the 63-212 (to 62 % of the chord on top and 78 % below, against 63 and 69 %). NACA suspected the same reason for the smaller gain at low Reynolds numbers, and a second one: laminar flow that separates on the 6-series sections (Technical Note 1945, page 10).

In the tunnel the 12 % pair is closer to the second pair: 24 and 29 % less drag at 3 and 6 million, against 14 and 21 % for the first pair and 26 % for the second. So a gain at 1 million and lift 0.3 is possible, although XFOIL shows none there.

Best lift-to-drag ratio of the section, smooth surface:

| Reynolds number | NACA 2412 | NACA 63-212 | NACA 2415 | NACA 63-215 |
|---|---|---|---|---|
| 3 million, measured | 96 | 104 | 98 | 90 |
| 3 million, XFOIL | 117 | 97 | 119 | 106 |
| 6 million, measured | 109 | 107 | 105 | 105 |
| 6 million, XFOIL | 124 | 113 | 128 | 112 |
| 9 million, measured | 115 | 114 | 116 | 116 |
| 9 million, XFOIL | 134 | 122 | 136 | 120 |

Measured values are the best single point of the plot. For the NACA 2412 the XFOIL values are for the Reynolds numbers of the test, 3.1, 5.7 and 8.9 million. In the tunnel all four sections are about equal at 6 and 9 million. At 3 million the NACA 63-212 is 8 % better than the 2412, and the 63-215 is 8 % worse than the 2415.

The two results do not contradict each other. The 63 series has low drag only inside a narrow range of lift around its design value of 0.2, and the best lift-to-drag ratio mostly lies far above this range. There, at lift 0.6 to 1.1, XFOIL gives the four-digit sections 12 to 23 % too little drag, the laminar ones at most 10 %. So only the measured ratios count.

![Drag over lift at Reynolds 6 million for 12 and 15 % thickness: XFOIL and wind tunnel](figures/polars_re6.png)

## Checks

The six limits were written down in [PLAN.md](PLAN.md) before the runs. No limit was moved. Plan and results came online together, so the history of this repository does not show the order. The first three checks test the runs, the last three compare with the wind tunnel.

| Check | Result | Limit | |
|---|---|---|---|
| Best lift-to-drag ratio against public XFOIL polars, Reynolds 1 million | NACA 2412 +1.5 %, NACA 63-215 −0.5 % | 3 % | met |
| Mean difference in drag against the same polars | 0.8 % and 0.4 % | 3 % | met |
| 280 instead of 200 panels, best lift-to-drag ratio | at most 0.3 % | 1 % | met |
| Drag against the NACA tunnel, Reynolds 3 million, lift below 0.7 | 13 to 20 % too low | 15 % | **missed** |
| Difference in drag between NACA 63-215 and 2412, same tunnel tests | XFOIL −11 %, tunnel −11 % at lift 0.26; XFOIL −4 %, tunnel −8 % at lift 0.39 | 8 points | met |
| Maximum lift against the tunnel | +10 % and +12 % | 15 % | met |

- In the first run the NACA 2412 missed the first limit: 3.2 % instead of 3 %. The cause was the shape. XFOIL's built-in NACA 2412 adds the thickness vertically, NACA adds it at right angles to the mean line. With NACA's shape the limit is met.
- For the NACA 63-215 the plan took NACA's smoothed curve as printed in a later catalogue. With the points of the original plot the fourth limit is missed as well: 15 to 17 % too low at lift 0 to 0.7.
- The fifth limit is wide for a difference of this size. The first table of the results, at equal thickness, is the better test.
- The NACA 2415 was not part of the sixth check. There XFOIL gives 24 % too much maximum lift at Reynolds 3 million.

### Compared after the runs

After the first run more measured values were read from the original plots: 226 points for all four sections, the similar pairs, and NASA tests with transition fixed at 5 % of the chord, as in the calculation. The plan has no limits for them.

- At lift 0.3 XFOIL gives the difference between the sections to within 8 percentage points in all eight comparisons. For 12 % thickness this holds up to lift 0.3, for 15 % up to 0.6. Above that XFOIL gives the four-digit sections too little drag, and for the NACA 63-212 it ends the range of low drag too early.
- The drag of a single smooth section is less exact. At lift 0 to 0.45 XFOIL is 10 to 20 % too low for three sections. For the NACA 63-212 it lies between 14 % too low and 6 % too high.
- With transition fixed at 5 % XFOIL is 1 to 15 % too low at lift 0.15 to 0.7. This was measured in flight on a wing with the NACA 63-215 and in a wind tunnel on the NACA 2412. On the same wing in flight with free transition XFOIL is 15 % too low on average; single points lie between 27 % too low and 3 % too high.
- NACA's rough nose carried coarse grains, harsher than normal wear in service (Report 824, page 24). There XFOIL is 15 to 28 % too low at lift 0 to 0.7, and up to 60 % above that. Only the difference between the sections can be compared.

## What it means for an aircraft

An example: a rectangular wing of 12 m span and aspect ratio 8 on an aircraft of 750 kg at sea level. Everything that is not the wing gets a drag coefficient of 0.020; this is an assumption. Lifting-line theory adds the induced drag. This is the drag of the whole aircraft with a 63-series wing against a four-digit wing (two values: 12 and 15 % thickness):

| Speed in m/s | Lift coefficient | Measured drag of the sections | XFOIL, free transition | XFOIL, transition fixed at 5 % |
|---|---|---|---|---|
| 40 | 0.42 | −4 % and −3 % | −1 % and −3 % | −1 % |
| 50 | 0.27 | −6 % and −4 % | −4 % | −1 % |
| 60 | 0.19 | −7 % and −5 % | −5 % | −1 % |
| 70 | 0.14 | −6 % | −5 % | −1 % |

The third column takes the drag that NACA measured on smooth models at 3, 6 and 9 million, interpolated to the Reynolds number of the flight (4 to 7 million). With 0.012 to 0.030 for the rest of the aircraft the saving at 50 m/s is 3 to 8 %. With NACA's rough nose 1 to 2 % less drag is left at 50 m/s. At 40 m/s the lift is above 0.3, where XFOIL misses the gain of the 12 % section.

The saving needs a smooth wing: waves and steps small enough for laminar flow, and few insects on the nose. NASA measured such a wing in flight, a composite wing with the NACA 63-215 and no special preparation of its contour. At lift below 0.5 its drag was on average 4 % above the wind-tunnel curve; single points lie between 7 % below and 20 % above it.

Ordinary wings of the 1940s did not reach this. Sections as aircraft makers delivered them had a minimum drag coefficient of about 0.0070 to 0.0080 in nearly all cases, whatever the section. NACA concluded that the type of section made little difference there, but only for the Reynolds numbers of military aircraft (Report 824, page 27). At 9 to 10 million, nearer to this example, two of the three pairs of delivered sections in that report still show 22 and 41 % less drag for the laminar section (figures 30 and 31); the third shows almost no difference (figure 32).

## Limits

- The result holds for the 63 series with a design lift of 0.2. The other laminar sections were calculated only to compare XFOIL with the tunnel. In NACA's tests at Reynolds 6 million the 63 series has 22 to 23 % less minimum drag than the four-digit sections, the 65 series about 31 % and the 66 series about 43 % (Report 824, figure 12). For 6-series sections with a design lift of 0.4 NACA reports higher best lift-to-drag ratios than for the NACA 23012 (page 18).
- The measured differences are uncertain by a few points. For 12 % thickness they are 24, 29 and 25 % at 3, 6 and 9 million, and NACA's averaged lines for the minimum drag give 23 % at 6 million.
- Part of the difference comes from the trailing edge. NACA's four-digit sections end 0.25 to 0.3 % of the chord thick, the 63 series ends sharp. With the same trailing edge on both, sharp or blunt, the difference at Reynolds 6 million is 18 to 21 % instead of 21 to 22 %.
- The result depends on the turbulence that is assumed for the air (Ncrit). The XFOIL manual gives 9 for an average wind tunnel and 10 to 12 for a clean one. The plan fixed 9, the standard value, before the runs. For 12 % thickness and Ncrit 5 to 13 the difference is −13 % to +15 % at Reynolds 1 million, −21 % to −7 % at 3 million and −21 % to −18 % at 6 million.
- The agreement with the similar pairs depends on two choices. NACA does not print the design lift that it measured, so XFOIL's drag is taken at the design lift from theory: 0 without camber, 0.51 for the 4412 and 4415, 0.4 for the laminar sections with camber. The measured one can differ from it (Report 824, page 18). With a lift of 0.4 or 0.6 for the 4412 and 4415, or with the lowest drag of each section, the largest gap between XFOIL and NACA is 8 to 11 points instead of 6. With Ncrit 11 instead of 9 it is 13 points. At 6 and 9 million the gap stays within 5 points in all these cases. With lift and Ncrit both changed it is 13 to 16 points, and 4 to 8 points at 6 and 9 million.
- Technical Note 1945 has three more laminar sections of 15 % thickness, from the 64, 65 and 66 series, which are left out here. With the 64(2)-415 against the 4415 the gain at low Reynolds numbers is smaller than with the 63(2)-415: 5 % more drag at 0.7 million and 10 % less at 1 million. From 2 million on both gain about the same.
- Transition fixed at 5 % of the chord is not the same as a rough nose: XFOIL then gives a best lift-to-drag ratio of 101 to 110, NACA measured 57 to 62. Only the drag at cruise lift is therefore compared.
- NACA's values are for smooth models of 61 cm chord in very quiet air, corrected for the tunnel walls. Other tunnels differ by more than the reading error of 0.0001.
- Sections only: two-dimensional, incompressible flow, no flap, no waviness, no rivets, no insects.
- 1,260 of the 24,947 angles have no result. XFOIL did not converge there, or it had stopped at a lower angle before. Most of them belong to the runs with fixed transition, which break off at high angles. They are listed in [data/missing.csv](data/missing.csv).
- The 63-series shapes come from the 51 points of the NACA table. For the similar pairs the 64(1)-012 comes from NACA's table too. The 64(1)-412 has the thickness of the 64(1)-012 and the 63(2)-415 that of the 63-215, both on NACA's mean line a = 1.0.

## What was wrong in the first version

| | First version | This study |
|---|---|---|
| Best lift-to-drag ratio at Reynolds 1 million, NACA 2412 | 46.8 | 102.9 |
| The same, NACA 63-215 | 67.3 | 98.4 |
| Best ratio at Reynolds 3 million, NACA 2412 and 63-215 | 58 and 79 | 96 and 90, measured |
| Drag at 4 degrees, Reynolds 1 million, NACA 2412 and 63-215 | 0.0159 and 0.0116 | 0.0070 and 0.0070 |
| Maximum lift coefficient, NACA 2412 and 63-215 | 2.05 and 1.91 | 1.52 and 1.37 |
| Camber of the NACA 63-215 | 2 % | 1.1 % |
| Sections compared | 12 % against 15 % thickness | equal thickness |

![Lift-to-drag ratio over the angle of attack at Reynolds 1 million: this study and the two best values of the first version](figures/first_version.png)

The first version called itself validated, but gave no number for any comparison. The 42 % did not even fit its own drag values: 0.0116 against 0.0159 is 27 % less. It also named the NACA 64-210, a 3D wing and stability derivatives without a result. XFLR5 uses XFOIL, so the numbers should have matched. The project files of the first version were never part of this repository, so the cause cannot be traced here. The [old report](https://github.com/Dineshnae/nlf-airfoil-cfd-xflr5/tree/437adf4) stays in the history.

## How it was made

The first version was my own work with XFLR5. When its numbers did not hold, I decided to have the study run again. AI coding agents (Claude Code) did this on 29 December 2026: they wrote the plan, the scripts and the texts, ran XFOIL and read the tunnel values. Other agents were asked to refute the result. They found the wrong shape of the NACA 2412 and 2415, the effect of the trailing edge, a pair of NACA sections that shows no gain at Reynolds 1 million, how much the agreement with NACA depends on the settings, and more measured values.

The repository keeps the name of the first version so that old links still work.

## Run it yourself

On Ubuntu:

```
git clone https://github.com/Dineshnae/nlf-airfoil-cfd-xflr5 && cd nlf-airfoil-cfd-xflr5
sudo apt-get install xfoil gcc python3
gcc -shared -fPIC -o nofpe.so scripts/nofpe.c
python3 scripts/run_polars.py /usr/bin/xfoil data --preload "$PWD/nofpe.so"
python3 scripts/checks.py data
python3 scripts/wing.py data
python3 -m unittest discover -s tests
```

All 247 polars take about twenty-five minutes on a laptop. The Ubuntu package of XFOIL stops at invalid floating-point operations; `nofpe.c` switches that off and changes nothing else. Checks 1 and 2 need the public polars of airfoiltools.com, which are not part of this repository; without them the script repeats the stored result. Every run has a time limit, because XFOIL can hang, so a new run can end with a few points more or less; the last command then reports a different number of points. On every push GitHub runs four polars again and compares them with the stored points.

## Files

| Path | Content |
|---|---|
| `laminar_airfoil_report.pdf` | the study as a report |
| `PLAN.md` | question, runs, checks and limits, written before the runs; changes after the first run |
| `data/points.csv` | every converged point: lift, drag, moment, transition |
| `data/results.json`, `data/wing.json` | the calculated results that the texts quote |
| `data/polars/`, `data/shapes/` | the files as XFOIL wrote and read them |
| `data/compare/tunnel.csv` | tunnel values for the checks, read before the runs |
| `data/compare/tunnel_max_lift.csv` | maximum lift in the tunnel; the two values of the sixth check were read before the runs, the others after the first run |
| `data/compare/first_version.csv` | numbers of the first version |
| the other files in `data/compare/` | measured values that were read after the first run |
| `scripts/` | shapes, runs, checks, wing, figures, report |

## Sources

- I. H. Abbott, A. E. von Doenhoff, L. S. Stivers: [Summary of Airfoil Data](https://ntrs.nasa.gov/citations/19930090976), NACA Report 824, 1945
- L. K. Loftin, H. A. Smith: [Aerodynamic Characteristics of 15 NACA Airfoil Sections at Seven Reynolds Numbers](https://ntrs.nasa.gov/citations/19930082618), NACA Technical Note 1945, 1949 (the similar pairs, figure 16a)
- B. J. Holmes, C. J. Obara, L. P. Yip: [Natural Laminar Flow Experiments on Modern Airplane Surfaces](https://ntrs.nasa.gov/citations/19840018592), NASA TP-2256, 1984 (the wing in flight, figure 37)
- E. J. Rodgers, H. C. Seetharam, W. H. Wentz: [Experimental Studies of Flow Separation of Three Airfoils at Low Speeds](https://ntrs.nasa.gov/citations/19840020667), NASA CR-3530, 1982 (NACA 2412 with fixed transition, figure 7B)
- F. Bertagnolio et al.: [Wind Turbine Airfoil Catalogue](https://backend.orbit.dtu.dk/ws/portalfiles/portal/7728949/ris_r_1280.pdf), Risø-R-1280, 2001 (NACA 63-215 in the checks)
- M. Drela: [XFOIL](https://web.mit.edu/drela/Public/web/xfoil/)
- 63-series shapes: [UIUC Airfoil Coordinates Database](https://m-selig.ae.illinois.edu/ads/coord_database.html)
- Public polars for the first two checks: [airfoiltools.com](http://airfoiltools.com)

## Author

Dinesh Natarajan, aerospace engineer (MSc, University of Salford), Bengaluru. [GitHub profile](https://github.com/Dineshnae) · [LinkedIn](https://linkedin.com/in/dinesh-natarajan-baaa95206)
