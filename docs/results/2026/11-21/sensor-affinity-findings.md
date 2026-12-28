# Full-trace affinity of the two thermal voltage channels

2026-11-21 · `en02/sensor-affinity/1.0.0` · exact finite-data compatibility.

The two literal voltage channels are not uniformly related by any instantaneous
affine function within 0.1 mV in any of the five complete recorded traces.
The [study](../../../../successors/sensor-affinity-v1/results/study.json)
computes the globally smallest bottom-channel residual over every real gain
and offset, keeping top-channel readings at their literal recorded values.
The [separate audit](../../../../successors/sensor-affinity-v1/results/audit.json)
matches full-row primal upper bounds to exact signed-weight lower bounds.
No optimization heuristic or finite slope search is needed to trust the lower.

| Rest label (min) | Source rows | Exact optimum enclosed in mV, outward |
| --- | ---: | --- |
| 4 | 27,333 | [0.191037735, 0.191037736] |
| 8 | 45,298 | [0.194602272, 0.194602273] |
| 10 | 53,568 | [0.180482784, 0.180482785] |
| 16 | 79,925 | [0.180431547, 0.180431548] |
| 32 | 151,706 | [0.215187823, 0.215187824] |

All 20 authored 0/1/10/100 microvolt bottom-channel budget roles are excluded.
These are sensitivity budgets, not manufacturer uncertainty or physical sensor
error specifications. The predictor channel is not given an uncertainty model.
A nonzero target residual does not identify sensor defects, thermal gradients,
lag, cell behavior or any other physical cause. Compatible data would likewise
not prove that the sensors measure a common physical state.

## Why the finite-data optimum is global

For a fixed gain a, the narrowest vertical affine strip has offset halfway
between max(yi-a xi) and min(yi-a xi). Its half-width is the minimum residual
for that gain. Exact dyadic scaling and a convex hull locate a candidate gain.
The independent checker does not import the optimizer or reconstruct its hull.

For any signed weights wi with sum wi=0, sum wi xi=0 and sum|wi|<=1,
sum wi yi is a lower bound on the largest absolute residual for every real
gain and offset. Each trace supplies three actual raw rows and rational weights
whose lower equals its computed optimum. The checker reopens those coordinates
from the accepted table and checks all 357,830 upper inequalities. Five matching
lower/upper certificates prove the finite-sample optima, including negative
gain alternatives. This proof and the full model are in the frozen
[reference](../../../../successors/sensor-affinity-v1/reference.md).

## Source and verification boundary

All 357,830 thermal rows and 1,073,490 numeric cells come from the unchanged
[accepted source intake](gitt-thermal-findings.md). No row is filtered, smoothed,
resampled or pooled across labels. The primary reads canonical binary64 hex;
the audit independently interprets hexadecimal significands and integer powers
of two. Both complete study/audit replays pass on Python 3.11 and 3.12.
Thirty authored mathematical and model controls pass per runtime.
The source bytes, Fraction arithmetic and written model remain shared; this
is not a formal program proof or independent physical validation.

Three complete [fit](sensor-affinity-fits.csv), [dual](sensor-affinity-duals.csv)
and [budget](sensor-affinity-budgets.csv) tables retain 40 rows and 185 cells.
Ten focused alterations of an actual first-trace certificate are refused after
one positive full audit. These are focused certificate controls, not ten
whole-cohort replays. Six derived FND-01 artifacts and 18 payload/producer/unit
refusals pass; envelope integrity does not establish physical interpretation.

Four native commands pass, including 25 native unit controls per runtime,
the original eight pilot/816 main attempts and independent Decimal accounting
of all 816 main rows. All old feasible/infeasible counts, scientific failures
and raw electrical studies remain unchanged. This raw channel regression is
not admitted into the pack-accounting model. The [owner receipt](sensor-affinity-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-21/sensor-affinity-verification.json)
record final preservation and readback checks.

The public [Mendeley V1 page](https://data.mendeley.com/datasets/98thdkgp8z/1)
was checked for context. The existing journal full-text403 was not retried.
A search for public author/institutional text did not yield readable calibration;
a candidate DOI open returned a tool accessibility error. No full article or
calibration coefficient was read. The [source review](../../../../successors/sensor-affinity-v1/source-review.md)
keeps this distinct from the existing complete raw object and notebook.

## What remains necessary

The five rest labels do not establish five independent physical cells. Literal
paired columns do not establish simultaneous physical sensing or registration
with the electrical clock. Regression gains have units V/V, not V/W or K/V;
offsets do not identify drift. No heat, temperature, joules, entropy or chemistry
ranking is inferred. Source specimen identity, sensor calibration and uncertainty,
clock mapping and dynamic thermal-transfer evidence remain necessary before
physical inversion or downstream pack use.

Storage Guard failed at 4.8 GiB free versus 34 GiB required. No reserve exception,
installation, environment, build, database, worktree or source-tree copy was
created. Source export/fresh installation remain unexecuted. No new measured
data, source body, hardware, operating authority, publication or recovered-laptop
inspection/merge follows. The full portfolio goal remains active.
