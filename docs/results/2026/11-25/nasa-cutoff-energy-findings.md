# The frozen NASA voltage models rarely predict the measured cutoff

Measured voltage crosses **2.7 V in 389 of 400 discharges**.
Of the four frozen voltage models, only monotone one-RC predicts
any of these crossings, reaching **22 of 389**. All 22 occur in
the 24 °C pulsed cohort. Nineteen are in B0025 and B0026, the
earlier fitting and selection cells. Three are in B0027 and none
in B0028. None of the models predicts a 2.7 V crossing in the
4 °C cohort, where 277 of 288 measured traces cross.
[NASA archive and channel definitions](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets) ·
[Frozen protocol](../../../../successors/nasa-cutoff-energy-v1/protocol.json)

| Threshold | Measured crossings | Monotone Rint matches | Monotone one-RC matches | Quadratic Rint matches | Quadratic one-RC matches | All four match |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2.7 V | 389 | 0 | 22 | 0 | 0 | 0 |
| 3.0 V | 393 | 83 | 83 | 84 | 84 | 83 |
| 3.3 V | 394 | 113 | 113 | 116 | 113 | 113 |

Every predicted crossing in this comparison has a measured crossing
in the same discharge. A trace above cutoff throughout its available
support remains right-censored. Coverage counts include those traces.
Timing and own-stop energy errors use only the paired crossings,
with a separate common subset for comparisons between models.

## Error from moving the stop

At 3.3 V, all four models cross in 113 discharges. This is all 112
pulsed records and one cold record. On that common subset,
integrating predicted voltage up to the measured crossing gives
energy MAE of **0.029–0.066 Wh**. Integrating each model up to its own
crossing raises the energy MAE to **0.675–0.818 Wh**.

| Model | Energy MAE at measured stop (Wh) | MAE from moving the stop (Wh) | Energy MAE at own stop (Wh) | Stop-time MAE (s) |
| --- | ---: | ---: | ---: | ---: |
| Monotone Rint | 0.029 | 0.680 | 0.707 | 379.8 |
| Monotone one-RC | 0.046 | 0.650 | 0.675 | 349.2 |
| Quadratic Rint | 0.066 | 0.796 | 0.809 | 533.8 |
| Quadratic one-RC | 0.061 | 0.777 | 0.818 | 485.4 |

The signed error at the measured stop and the signed change from
moving that stop add to the own-stop energy error on each discharge.
At 3.0 V, the common subset shows the same pattern. Own-stop energy
MAE is 0.352–0.499 Wh, versus 0.078–0.089 Wh at the measured stop.
The 22 paired 2.7 V cases give 0.079 Wh own-stop energy MAE for
monotone one-RC, with 367 observed crossings outside that model's
paired subset.
[Exact per-discharge outcomes and matched summaries](../../../../successors/nasa-cutoff-energy-v1/results/study.json)

## Measurement boundary and verification

The models use the initial measured voltage and entire recorded
current path. Each time and energy result adopts affine interpolation
between samples and a first-crossing rule with zero required dwell.
Energy is signed terminal work in Wh. The comparison identifies
error on these records with fixed coefficients. New duty cycles,
inter-sample waveforms, pack energy and safe voltage thresholds
remain separate evidence questions.

The independent Decimal80 voltage and integration calculation
reconstructs 653,712 modeled voltage samples and checks all 4,800
model/cutoff roles. Both Python runtimes reproduce the study and
audit byte for byte.
[Independent audit](../../../../successors/nasa-cutoff-energy-v1/results/audit.json) ·
[Verification](nasa-cutoff-energy-verification.json)
