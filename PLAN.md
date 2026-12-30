# Plan of the second study

Written on 29 December 2026, 17:44 Indian time, before the first run of the study. The public XFOIL values and the wind-tunnel values named below were known when the limits were set.

## Question

How much drag does a laminar-flow section of the NACA 63 series save against a conventional NACA four-digit section, at which lift and at which Reynolds number, and what is left of it when the nose is dirty?

## Sections

| Pair | Conventional | Laminar flow |
|---|---|---|
| 12 % thick | NACA 2412 | NACA 63(1)-212 |
| 15 % thick | NACA 2415 | NACA 63(2)-215 |

The first study compared NACA 2412 (12 % thick) with NACA 63-215 (15 % thick). That mixes two effects, thickness and laminar flow. This study compares equal thickness, and keeps the old pair beside it.

## Runs

XFOIL 6.99, incompressible, 200 panels, angle of attack from -5 to 20 degrees in steps of 0.25.

1. Main set: four sections, Reynolds 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6 and 9 million, free transition, Ncrit 9.
2. Dirty nose: the same with transition fixed at 5 % of the chord on both sides.
3. Sensitivity to the air: Ncrit 5, 11 and 13 at Reynolds 1, 3 and 6 million.
4. Numerics: 120, 160, 240 and 280 panels at Reynolds 1 and 6 million, for NACA 2412 and 63(2)-215.
5. Tunnel conditions: NACA 2412 at Reynolds 3.1, 5.7 and 8.9 million.

A point that does not converge is tried again from below and from above in steps of 0.1 degrees. What is still missing then is listed, not filled in.

## Checks and their limits

| No. | Check | Limit |
|---|---|---|
| 1 | Against the public XFOIL polars of airfoiltools.com, NACA 2412 and 63-215, Reynolds 1 million, Ncrit 9: peak L/D | within 3 % |
| 2 | The same, mean difference in drag from -4 to 8 degrees | within 3 % |
| 3 | Panels: change of peak L/D between 200 and 280 panels | below 1 % |
| 4 | Wind tunnel (NACA), Reynolds 3 million, both sections: drag at the measured points below a lift coefficient of 0.7 | within 15 % |
| 5 | Wind tunnel: difference in drag between 63(2)-215 and 2412 at lift coefficients 0.26 and 0.39 | within 8 percentage points of the measured difference |
| 6 | Wind tunnel: maximum lift of both sections at Reynolds 3 million | within 15 % |

A missed limit is reported as missed. No limit is changed after the runs.

## Changes after the first run

Written on 29 December 2026, 18:42 Indian time, after two other AI agents had checked the first run. The limits above were not changed.

1. The first run used XFOIL's built-in NACA 2412 and 2415. That generator sets the thickness straight up; NACA sets it square to the mean line. Near the nose the two differ by up to 0.0016 of the chord. All polars of the two sections were run again with NACA's shape. With the built-in shape check 1 missed its limit for the NACA 2412: 104.6 against 101.4, 3.2 %.
2. Added: both pairs with the same trailing edge, once sharp and once blunt, because the 63 series ends sharp and NACA's four-digit sections do not.
3. Added: a second sweep from 8 degrees where the lift still rises at the last converged point. Where no maximum of lift is found, none is given.
4. Added: tunnel values for all four sections, taken from the original plots by a second agent after the first run, and values from three more reports of NACA and NASA. The plan has no limits for them.
5. The plan calls the values of the NACA 63-215 in check 4 measured points. They are not: they come from NACA's smoothed curve, as a later catalogue printed it. The points of the original plot are compared as well.

Written on 29 December 2026, 21:07 Indian time, after three more AI agents had checked the study before it was published:

6. The plan says that every missing point is tried again. Beyond the last result of a run the search ends after two failures in a row, because XFOIL can hang there.
7. Added: a third pair of NACA's similar sections, 64(1)-012 against 0012. Until then only the two pairs that favour the laminar section had been quoted.
8. Added: XFOIL runs for all three pairs, with the same settings and at the Reynolds numbers of NACA's tests, to compare XFOIL with measurements below 3 million. The plan has no limit for them.

Written on 29 December 2026, 22:12 Indian time, after two more AI agents had checked the study before it was published. The limits above were not changed.

9. NACA did not form the similar pairs of points 7 and 8. They were chosen in this study from figure 16(a) of NACA TN 1945.
10. Added: XFOIL runs for the three pairs with Ncrit 11, 42 polars, made between 21:31 and 21:39. The XFOIL manual gives 9 for an average wind tunnel and 10 to 12 for a clean one.
11. Added: the comparison of the three pairs with a lift of 0.4 and 0.6 for the 4412 and 4415, and with the lowest drag of each section. Below Reynolds 6 million the agreement with NACA depends on these choices and on Ncrit. The plan has no limit for it.
12. Added: NACA's values for the 64(2)-415. It is as similar to the 4415 as the 63(2)-415 is, and below 2 million its gain is smaller.
13. The drag of the wing in flight against the wind tunnel was quoted in the texts, but no script calculated it. Now checks.py does.

Written on 29 December 2026, 22:52 Indian time, after one more AI agent had read the study before it was published. The limits above were not changed.

14. Added: the comparison of point 11 with lift and Ncrit both changed. The largest gap to NACA is then 13 to 16 points, and 4 to 8 points at 6 and 9 million. The plan has no limit for it.
