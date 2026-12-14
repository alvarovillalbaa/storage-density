# Early measurements reduce warm-to-cold LG M50 energy error

Across six Stanford LG M50 discharges at a nominal 5 °C and 5 A,
using the observed target work through **3.6 V** plus the median
remaining work of three Chen 25 °C donors lowers mean absolute
error to **1.305 Wh**, from **5.339 Wh** with absolute donor work.
The forecast is for usable terminal work through 3.2 V. Measuring
through 3.5 V consumes more of the discharge and raises the mean
error to **1.442 Wh**. The 3.6 V anchor gives the lowest Chen-to-cold
mean error of the three anchors at each of the five evaluated cutoffs.
[Chen measurements](https://zenodo.org/records/4032561) ·
[Stanford measurements](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Target setting | Donor reference | Absolute donor MAE (Wh) | Anchor 3.7 V | Anchor 3.6 V | Anchor 3.5 V |
|---|---|---:|---:|---:|---:|
| 5 °C | Chen 25 °C | 5.339 | 1.605 | 1.305 | 1.442 |
| 5 °C | Stanford 25 °C | 4.160 | 0.927 | 0.784 | 0.930 |
| 5 °C | Stanford 5 °C | 2.082 | 0.672 | 0.297 | 0.423 |
| 25 °C | Chen 25 °C | 1.940 | 0.734 | 0.648 | 0.631 |
| 25 °C | Stanford 25 °C | 1.268 | 0.209 | 0.239 | 0.224 |

Each row shows mean absolute error on six target traces at the 3.2 V
cutoff. The Stanford references exclude the target's published cell
label at both temperatures. The two Stanford controls coincide at 25 °C.

With Chen donors, all 30 cold cell-cutoff comparisons improve for
each anchor even under the adjacent-sample loss bounds. At 3.2 V,
the 3.6 V anchor cuts the largest error from 7.776 to 1.672 Wh.
All six forecasts still overestimate work at this cutoff, even under
the sample brackets. Using same-temperature Stanford donors at 3.6 V
leaves a mean signed error of +0.028 Wh and a mean absolute error of
0.297 Wh. Measured mean currents across all 15 traces range from
4.99999 to 5.00040 A.

At 5 °C, the work measured through 3.7 V spans **0.15–33.05%** of the
work each cell eventually delivers through 3.2 V. The 3.7 V contact for
label 2 occurs 1.95 seconds after its first loaded sample. The 3.6 V anchor
uses **6.10–46.60%**, and 3.5 V uses **37.42–59.21%**. The same anchor
voltage can therefore expose very different fractions of the eventual
energy. These fractions are outcomes of the recorded trajectories.

The analysis reuses published, previously inspected discharges. Actual
cell temperature, rest and charge histories, and test campaign are
confounded. The gain intervals address adjacent samples with the same
actual work in both losses. Prospective prediction on new lots and pack
performance remain open. [Method](../../../../successors/m50-cold-prefix-transfer-v1/README.md) ·
[Exact results](../../../../successors/m50-cold-prefix-transfer-v1/results/study.json) ·
[Verification](m50-cold-prefix-transfer-verification.json)
