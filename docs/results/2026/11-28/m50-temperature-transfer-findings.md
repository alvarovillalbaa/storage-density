# A bounded temperature correction improves LG M50 interpolation

Estimating a temperature correction on two cells and applying it to
the third reduces the largest voltage error in **all three holdouts**.
The primary comparison uses first-sample charge alignment and
measured surface temperature. It interpolates 2.5 and 5 A from
the held-out cell's 0.5 and 7.5 A voltage curves, on their common
support through the measured 3.0 V cutoff. The maximum error across
the three cells falls from **28.295 mV to 16.704 mV**. Across both
query currents, the largest absolute cumulative work error decreases
from **76.326 mWh to 42.065 mWh**. [Chen et al. data](https://zenodo.org/records/4032561)

| Held-out cell | Peak error, voltage only (mV) | Peak error, with temperature (mV) | Largest cumulative work error, voltage only (mWh) | Largest cumulative work error, with temperature (mWh) |
|---|---:|---:|---:|---:|
| 02 | 27.858 | 15.894 | 75.045 | 41.161 |
| 03 | 28.295 | 15.864 | 76.326 | 42.065 |
| 04 | 27.719 | 16.704 | 75.065 | 41.899 |

All twelve donor fits, spanning both temperature signals and both
alignments, reach the registered upper bound of +5 mV/K. The three
primary holdouts therefore apply the same correction as a fixed
+5 mV/K rule. The best bounded fits selected directly on the held-out
cells give the same primary errors. Across all 24 held-out
cell-current-channel-alignment comparisons, the correction lowers
peak voltage error and absolute cumulative work error relative to
zero coefficient. All 24 still exceed the 10 mV diagnostic target.
With last-sample alignment and surface temperature, cell 03 still
needs **47.359 mV**, with its largest error at the beginning of
common support on the 2.5 A curve.

The comparison uses fixed measured anchor curves and measured
query temperatures. Here, the signed work error integrates
measured minus interpolated voltage over matched passed charge.
First-sample work ends at approximately 4.420 to 4.444 Ah of
common support. All six primary work errors remain negative at
its endpoint. The result describes conditional interpolation
on these three previously studied cells. Independently varied
currents and temperatures, measured starting state of charge,
prospective cutoff prediction, and pack behavior remain open.

The audit rereads the source voltages and temperatures and
reconstructs 8,969 aligned cell knots. It verifies 24 bounded
optima from active residual slopes and 72 curve scores, including
interior extrema of the signed work integral. Python 3.11
reproduces the archived result byte for byte in the isolated
source export. [Exact results](../../../../successors/m50-temperature-transfer-v1/results/study.json) ·
[Method](../../../../successors/m50-temperature-transfer-v1/README.md) ·
[Verification](m50-temperature-transfer-verification.json)
