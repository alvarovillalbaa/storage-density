# Early measurements improve LG M50 energy transfer between labs

Using a target cell's measured energy up to **3.7 V** improves
predictions of work delivered to 3.2 V in both directions between
the Stanford and Chen archives. Adding the other lab's median
remaining work to that measured amount lowers mean absolute
error from **1.157 to 0.672 Wh** on Chen cells and from **1.940
to 0.734 Wh** on Stanford cells. The additive forecast improves
61 of the 63 cell-cutoff comparisons across 3.6–3.0 V. For
49 comparisons its worst absolute error stays below the absolute
donor estimate's best error under the adjacent-sample brackets.
[Stanford archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Chen archive](https://zenodo.org/records/4032561)

| Target archive | Cutoff (V) | Absolute donor MAE (Wh) | Add measured prefix (Wh) | Also scale the remaining work (Wh) | Same-lab additive reference (Wh) |
|---|---:|---:|---:|---:|---:|
| Chen | 3.2 | 1.157 | 0.672 | 0.574 | 0.020 |
| Stanford | 3.2 | 1.940 | 0.734 | 1.607 | 0.209 |
| Chen | 3.0 | 0.867 | 0.382 | 1.000 | 0.054 |
| Stanford | 3.0 | 1.257 | 0.568 | 2.650 | 0.499 |

Scaling the donor remainder by the ratio of energies between
3.9 and 3.7 V improves both means at 3.2 V compared with using
the absolute donor estimates. At 3.0 V it worsens both means.
The median early-window energy is 4.351 Wh in Chen and 3.846 Wh
in Stanford. Scaling raises the mean forecast for Chen targets
and lowers it for Stanford targets relative to the additive model.
The scaled model overestimates all three Chen targets and
underestimates all six Stanford targets at 3.0 V.

The prediction uses a measured share of the target discharge.
The first 3.7 V contact occurs after 34.9–35.6% of the work
eventually delivered to 3.2 V in these Chen records and
19.4–36.8% in the Stanford records. Target observations after
3.7 V are used only for evaluation. Same-lab donors exclude
the entire target cell. The earlier study's measured 2.7 V
work served a different evaluation and is outside these predictors.

The exact source calculation uses the same six Stanford and
three Chen discharges at approximately 5 A and a 25 °C chamber
setting. Actual temperatures, rest durations, instruments and
specimen histories vary between the archives. The neighboring
sample brackets address the recorded stop intervals. Physical
voltage uncertainty, independent production lots, prospective
prediction and pack behavior remain open. The independent audit
reconstructs 81 stop energies and all 378 forecasts.
[Method](../../../../successors/m50-prefix-lab-transfer-v1/README.md) ·
[Per-cell results](../../../../successors/m50-prefix-lab-transfer-v1/results/study.json) ·
[Verification](m50-prefix-lab-transfer-verification.json)
