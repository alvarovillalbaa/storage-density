# LG M50 cutoff energy across two laboratories

At matched 5 A, all three Chen LG M50 cells delivered more energy to
2.7, 3.0 and 3.2 V than any of the six Stanford LG M50 cells. The
intervals from the samples bracketing each crossing were disjoint.
At 3.2 V, the smallest Chen lower bound exceeded the largest Stanford
upper bound by 0.309 Wh. These are cell-level comparisons of the recorded
discharges. [Frozen protocol](../../../../successors/m50-lab-transfer-v1/protocol.json) ·
[Recorded result](../../../../successors/m50-lab-transfer-v1/results/study.json)

| Cutoff | Stanford point range (Wh) | Chen point range (Wh) | Stanford outer stop interval (Wh) | Chen outer stop interval (Wh) |
|---:|---:|---:|---:|---:|
| 2.7 V | 15.167–16.395 | 16.868–16.924 | 15.164–16.396 | 16.856–16.928 |
| 3.0 V | 13.657–15.494 | 15.990–16.061 | 13.657–15.495 | 15.976–16.096 |
| 3.2 V | 10.354–14.102 | 14.487–14.635 | 10.351–14.102 | 14.410–14.705 |

## Fraction of energy retained

Each higher-cutoff energy is divided by the same cell's energy to
2.7 V. At 3.2 V, one Chen ratio interval overlapped the Stanford
envelope and two lay above it. At 3.0 V, all three lay above it.
Scaling by the target's measured 2.7 V energy reduced the mean absolute
error at both thresholds, with a residual of 0.516 Wh at 3.2 V.
This comparison uses a deeper discharge measurement of each target
cell as an input to the scaled estimate.

| Cutoff | Stanford outer retention interval | Chen point retention | Chen intervals above Stanford | Absolute median MAE (Wh) | Scaled median MAE (Wh) |
|---:|---:|---:|---:|---:|---:|
| 3.0 V | 90.040–94.528% | 94.794–94.900% | 3 of 3 | 0.867 | 0.141 |
| 3.2 V | 68.245–86.025% | 85.884–86.474% | 2 of 3 | 1.157 | 0.516 |

Across Chen's four successive discharge stages, all three cells retained
less at 3.2 V as current increased. The pooled stop intervals for successive
rates were disjoint. The sequence shares cells and changes temperature
and prior discharge history with current.

| Nominal current | 3.2 V point retention, Chen cells 02–04 |
|---:|---:|
| 0.5 A | 93.09–93.11% |
| 2.5 A | 91.47–91.62% |
| 5.0 A | 85.88–86.47% |
| 7.5 A | 77.85–79.28% |

## Measurement limits

Keeping every 30th Stanford sample and the final sample yielded gaps
of about 30 seconds. Across the six traces and three cutoffs, the
largest point-energy shift was 0.002843 Wh. The largest 3.2 V retention
shift was 0.01664 percentage points. This is one decimation control
on the Stanford curves. Across all twelve Chen discharge traces, the
largest reconstructed full-step energy discrepancy from the logged
cycler counter change was 0.000646 Wh. The cutoff intervals bound
the choice of stop time within adjacent recorded samples under the
stated reconstruction.

Both archives use a 25 °C setting for the selected tests. The
time-weighted Chen chamber channel averaged 27.21–27.26 °C on the
three 5 A traces. Published rest durations differ between the archives.
Temperature, preparation, specimen lot and instrumentation effects
remain unresolved. Separating them requires matched measured thermal
histories, preparation and specimen metadata. Generalization to
other lots, Wh/kg and pack performance remains open.
[Chen dataset](https://doi.org/10.5281/zenodo.4032561) ·
[Chen experimental methods](https://doi.org/10.1149/1945-7111/ab9050) ·
[Stanford dataset](https://doi.org/10.17632/kxsbr4x3j2.2) ·
[Stanford experimental methods](https://doi.org/10.1016/j.dib.2021.106894)

The first result and both source inputs are pinned. A Gitless source
export reproduced the Python 3.12 result byte for byte under Python
3.11 with socket and DNS access denied.
[Verification](m50-lab-transfer-verification.json)
