# A single gain recovers cutoff events more readily than their timing

At 4 °C, the cutoff-specific fit on other cells recovers up to
**207 of 277** observed 2.7 V crossings. The two models with 207
crossings have four and six predictions within one minute. The
quadratic one-RC fit gives the highest one-minute count, **23 of
277**, with 185 recovered events. Every unchanged model misses
all 277 cold crossings.
[Frozen protocol](../../../../successors/nasa-cutoff-calibration-v1/protocol.json) ·
[NASA source data](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

In the pulsed group, calibrating the whole voltage curve gives
the monotone one-RC model **51 of 112** measured stops within one
minute. The unchanged model gives 12 and cutoff-specific calibration
gives six. Cutoff calibration predicts 83 pulsed crossings in that
model, versus 63 for full-curve calibration.

## Timing and coverage

Entries show the number of paired observed and predicted crossings
and, after the slash, the number within one minute. Each denominator
is the total number of measured crossings in that condition.

| Condition | Frozen voltage shape | Unchanged | Same-condition voltage fit | Same-condition cutoff fit | Opposite-condition cutoff fit |
| --- | --- | ---: | ---: | ---: | ---: |
| 24 °C pulsed, 112 crossings | Monotone Rint | 0 / 0 | 0 / 0 | 83 / 2 | 112 / 0 |
| 24 °C pulsed, 112 crossings | Monotone one-RC | 22 / 12 | 63 / 51 | 83 / 6 | 112 / 0 |
| 24 °C pulsed, 112 crossings | Quadratic Rint | 0 / 0 | 0 / 0 | 84 / 0 | 112 / 0 |
| 24 °C pulsed, 112 crossings | Quadratic one-RC | 0 / 0 | 0 / 0 | 83 / 0 | 112 / 0 |
| 4 °C constant current, 277 crossings | Monotone Rint | 0 / 0 | 3 / 1 | 207 / 6 | 0 / 0 |
| 4 °C constant current, 277 crossings | Monotone one-RC | 0 / 0 | 4 / 0 | 207 / 4 | 0 / 0 |
| 4 °C constant current, 277 crossings | Quadratic Rint | 0 / 0 | 68 / 8 | 196 / 22 | 0 / 0 |
| 4 °C constant current, 277 crossings | Quadratic one-RC | 0 / 0 | 114 / 16 | 185 / 23 | 0 / 0 |

Among the paired cold cutoff fits, time MAE ranges from 433 to
808 seconds and terminal-work MAE ranges from 0.491 to 1.022 Wh.
The cold-trained cutoff fit recovers every pulsed event, with mean
signed timing errors 2,394–3,294 seconds early across the four
models. The warm-trained cutoff fits remain above the threshold
throughout the available cold traces. All eleven records with
no measured crossing remain censored in every arm.
[Complete per-cell and per-discharge results](../../../../successors/nasa-cutoff-calibration-v1/results/study.json)

## Calibration boundary

The calibrated trajectory scales the drop from the initial measured
voltage using one nonnegative fitted number. The cutoff fit uses
the largest modeled drop up to the observed stop. Its objective
penalizes overshoot on the right-censored training discharges.
The compared cutoff scales for the monotone one-RC shape range
from 1.061 to 1.143 in the pulsed leave-one-cell-out fits and
from 2.759 to 2.973 in the cold fits. Each gain fit excludes the
target cell. The earlier voltage-model studies used B0025 for fitting
and B0026 for selection. For B0027 and B0028 together, the monotone
one-RC model puts 9 of 56 stops within one minute after full-curve
calibration, two after cutoff calibration, and zero with the frozen
gain. All nine full-curve hits come from B0027.
[Earlier voltage-model protocol](../../../../successors/nasa-voltage-model-v1/protocol.json) ·
[Monotone voltage-model study](../../../../successors/monotone-charge-v1/README.md)

All forecasts remain conditional on the recorded current path. Current
profile, ambient temperature, cutoff settings and cell history vary
together in the two source conditions. The benchmark uses exposed
records and supports no independent estimate of out-of-campaign
performance. The one-minute comparison is an authored screen.

The independent Decimal80 calculation checks the 96 gain optima
and all 6,400 cutoff roles. Python 3.11 and 3.12 reproduce the
archived study and audit byte for byte.
[Audit](../../../../successors/nasa-cutoff-calibration-v1/results/audit.json) ·
[Verification](nasa-cutoff-calibration-verification.json)
