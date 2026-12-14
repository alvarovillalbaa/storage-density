# An affine current law misses terminal voltage in all three LG M50 cells

Even allowing a different nonnegative effective resistance at each charge
depth, the smallest uniform voltage residual across the four logged currents
is **94.41–115.12 mV** when aligned from the first discharge sample and
**16.58–23.83 mV** when aligned from the last. A model with constant
resistance needs **71.50–74.77 mV** under the latter alignment.

The study uses the archived 0.5, 2.5, 5 and 7.5 A discharges of cells
02, 03 and 04, covering about 4.923 Ah of observed common passed charge
per cell. It integrates logged current over the test clock and interpolates
voltage linearly in passed charge, without extrapolation or capacity
rescaling. [Chen et al. experimental archive](https://zenodo.org/records/4032561)

| Cell | Charge measured from | Common charge (Ah) | Minimum error, variable R (mV) | Minimum error, constant R (mV) | Charge requiring >5 mV | Charge requiring >10 mV |
|---|---|---:|---:|---:|---:|---:|
| 02 | First sample | 4.92252 | 106.61 | 106.61 | 91.55% | 35.38% |
| 02 | Last sample | 4.92252 | 17.25 | 74.77 | 54.30% | 7.96% |
| 03 | First sample | 4.92374 | 115.12 | 115.12 | 91.19% | 36.35% |
| 03 | Last sample | 4.92374 | 23.83 | 72.39 | 55.44% | 8.04% |
| 04 | First sample | 4.92293 | 94.41 | 94.42 | 91.70% | 34.81% |
| 04 | Last sample | 4.92293 | 16.58 | 71.50 | 54.00% | 8.99% |

With first-sample alignment, the largest required error occurs at the
deep end of the shared window for every cell. With last-sample alignment,
it occurs 0.064–0.069 Ah before the end in cells 02 and 04 and at the
opposite edge in cell 03. Across the full window, every cell still
requires more than 10 mV over part of the charge under either alignment.
The percentages above measure charge length on the interpolated curves.

The result bounds interpolation across nominal current for these recorded
sequences. The fixed sequence confounds current and test history, and
equal passed charge from an observed endpoint does not establish equal
physical state of charge. Interpreting the slope as a material property
would require measurements at controlled and independently matched
states. The 5 mV and 10 mV tolerances are diagnostic study choices.

The independent audit reread all 12 CSV discharge segments, reconstructed
5,450 sample intervals and checked 10,715 merged charge knots. It verified
both lower and upper bounds and recomputed the continuous charge fractions.
A Gitless copy of the read set reproduced the result byte for byte.
[Method](../../../../successors/m50-affine-current-envelope-v1/README.md) ·
[Exact results](../../../../successors/m50-affine-current-envelope-v1/results/study.json) ·
[Independent audit](../../../../successors/m50-affine-current-envelope-v1/results/audit.json) ·
[Verification receipt](m50-affine-current-envelope-verification.json)
