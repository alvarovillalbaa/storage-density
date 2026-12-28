# Hakadi start-time uncertainty at fixed quarter-current tolerance

The largest qualifying radii on the **0.1 ms grid** are
**23.0, 10.5 and 28.2 ms per trace** for the three selected
configurations. Each witness meets the 100 µA limit in all four
fixed quarters for every pair of independent start shifts in
the radius, with the inherited ±10 µA current and ±50 µV
voltage biases. Mean terminal power covers 912.733498 W plus
1 W of reserve, with the requirement rounded here.
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25) ·
[Prior duration experiment](hakadi-charge-rolling-span-findings.md)

| Parallel two-cell strings | Cap per cell (V) | Attained radius (ms) | First excluded radius (ms) | Worst witness quarter gap (µA), rounded | Witness reserve lower bound (W), rounded down |
|---:|---:|---:|---:|---:|---:|
| 80 | 4.0760 | 23.0 | 23.1 | 99.992 | 1.375 |
| 81 | 4.0400 | 10.5 | 10.6 | 99.980 | 1.549 |
| 82 | 4.0400 | 28.2 | 28.3 | 99.992 | 7.825 |

At 4.0400 V the extra string adds 17.7 ms of radius per
trace. At 28.2 ms, the two start errors can differ by up to
56.4 ms. This difference is measured relative to the chosen
nominal start on each trace. Each witness has its own nominal
start pair.

The exact search used 36 radius decisions and 765 start-pair
subdivisions. A witness certifies every smaller radius. An
excluded radius covers every eligible nominal start pair and
therefore excludes larger radii. The separately observed
archive signals have adjacent sample spacings of 101 or
102 ms. The grid spacing expresses numerical resolution
within the piecewise-linear interpolation.
Clock calibration, shared-current behavior in a connected pack,
and timing tolerance under a changing sample clock remain open.
[Frozen method](../../../../successors/hakadi-charge-start-jitter-v1/README.md) ·
[Exact search and witnesses](../../../../successors/hakadi-charge-start-jitter-v1/results/study.json) ·
[Source replay and audit](hakadi-charge-start-jitter-verification.json) ·
[EN-03 sizing screen](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-start-jitter-sizing.md)
