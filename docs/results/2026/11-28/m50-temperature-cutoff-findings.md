# A thermal correction reduces LG M50 work error across the cutoff band

The frozen thermal correction reduces the error in cumulative
energy delivered to the first voltage cutoff at **every threshold
from 3.0 to 3.2 V** for all six cell-current pairs. Both temperature
channels improve every paired cutoff. With surface temperature,
the largest error falls from **342.931 to 198.686 mWh**. With
surface-minus-chamber temperature, it falls to **205.751 mWh**.
The measured curve and both predictions cross every evaluated
threshold within their respective support.
[Chen et al. measurements](https://zenodo.org/records/4032561)

| Cutoff (V) | Mean absolute error, voltage only (mWh) | With surface temperature (mWh) | With surface minus chamber (mWh) |
|---:|---:|---:|---:|
| 3.0 | 220.491 | 143.567 | 149.145 |
| 3.1 | 211.280 | 119.175 | 125.813 |
| 3.2 | 277.795 | 132.101 | 142.107 |

Both thermal variants still **overestimate delivered energy at
every threshold**. The surface-temperature errors span
92.499–198.686 mWh. In its largest remaining error, cell 03 at
2.5 A reaches 3.0 V after a measured 4.644410 Ah. The prediction
reaches 3.0 V at 4.694909 Ah. Of the 198.686 mWh error, 46.216 mWh
comes from voltage error before the measured stop and 152.470 mWh
from continuing past it. The stopping charge accounts for about
77% of that energy error.

Each cell retains its previously fitted donor coefficient of
+5 mV/K. The measured 0.5 and 7.5 A curves anchor the predictions
at 2.5 and 5 A, and the query temperature is a recorded input.
The support ends with the shortest anchor or query-temperature
record. Work begins at the first logged discharge sample.
The full-band statement follows from the signed work error
being affine in squared cutoff voltage on each open interval.
Both error terms and their difference are positive at every
interval limit and at all exact cutoff breakpoints. This includes
first contact at a record minimum before a rebound.

The audit reconstructs the work from literal recorded rows and
checks 3,314 open intervals and 3,326 exact breakpoints over the
two temperature channels. The three cells share an experimental
rate order. Independent thermal perturbations, online temperature
availability, and energy delivered under actual control remain
open, as does transfer to a complete pack.
[Method](../../../../successors/m50-temperature-cutoff-v1/README.md) ·
[Exact threshold atlas](../../../../successors/m50-temperature-cutoff-v1/results/study.json) ·
[Verification](m50-temperature-cutoff-verification.json)
