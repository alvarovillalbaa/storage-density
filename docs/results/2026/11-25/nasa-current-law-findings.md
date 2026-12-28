# Current dependence changes cross-condition thermal prediction

With cooling held fixed, heating proportional to absolute current
improves prediction on all four 24 °C pulsed cells when trained on
the 4 °C constant-current cells. Average cell-level RMSE falls from
**15.856 K to 2.086 K**. The worst absolute error in that transfer
falls from 32.327 K to 7.274 K. The magnitude-linear response also beats
initial-temperature persistence in each of the four target cells.
[Measured archive](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets) ·
[Frozen protocol](../../../../successors/nasa-current-law-v1/protocol.json)

## Matched comparison

| Target condition | Training cells | Squared current (K) | Absolute current (K) | Nonnegative mix (K) |
|---|---|---:|---:|---:|
| 24 °C pulsed | Same condition | 1.885 | 1.310 | 1.383 |
| 24 °C pulsed | Opposite condition | 15.856 | 2.086 | 15.856 |
| 4 °C constant | Same condition | 1.669 | 1.683 | 1.669 |
| 4 °C constant | Opposite condition | 3.279 | 1.925 | 1.476 |

Each table entry averages four cell-level RMSEs, with equal weight
per discharge within each cell. All three laws use the same initial
measured temperature, ambient, current sample timing and previously
selected cooling time for each held-out cell. The 400 discharges
and all 163,428 sample readings match the earlier experiment. The
squared-current forecast reproduces the inherited per-discharge errors
within the registered tolerance.
[Complete cell and discharge scores](../../../../successors/nasa-current-law-v1/results/study.json)

## Why the two-term fit keeps the larger transfer error

On the four cold training cells, the squared-current law has a slightly
lower training MSE, 2.170 versus 2.201 K². The nonnegative mix selects
the squared-current boundary. The normalized Gram determinant of the
two thermal response columns is 2.949 × 10⁻⁵, corresponding to a column
cosine of about 0.999985. A constant nonzero magnitude or an on/off
profile with one nonzero level makes the columns exactly proportional.
Small differences between training curves can therefore coexist with
large differences once the input magnitudes change. In the reverse
transfer the nonnegative mix improves all four cold cells over the
squared-current fit.

These records support a sensitivity result for the assumed current
law. The two source conditions also differ in ambient temperature,
current profile, voltage cutoff and cell history. Other tests with
several imposed current magnitudes under the same conditions would
help distinguish the heat-input terms. The coefficients are effective
sensor-temperature responses in K/s at the registered current scale.
Physical heat-source partition and pack behavior remain open.
[General battery energy balance](https://doi.org/10.1149/1.3493755)

The independent Decimal50 calculation checks the training minima under
the registered fit rule and recomputes the residual summaries of all
978,168 nonanchor forecasts. Python 3.11 and 3.12 replay the archived
study and audit bytes.
[Numerical audit](../../../../successors/nasa-current-law-v1/results/audit.json) ·
[Verification](nasa-current-law-verification.json)
