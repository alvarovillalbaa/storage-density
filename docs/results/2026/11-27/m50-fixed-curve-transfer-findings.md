# Fixed finite-rest voltage curves transfer to two of three Warwick cells

The fixed 60 s and 180 s curves meet the inherited **±9.45 mV**
allowance in two of the three retrospective cell holdouts. LG M50
cell 02 requires about **±12.35 mV**, even after inferring its four
starting offsets within the inherited 25.790063 mAh span. Each fold
uses two cells to fit the curves and keeps both curves fixed during
evaluation of the third cell. [Warwick cell logs](https://zenodo.org/records/4032561) ·
[Frozen method](../../../../successors/m50-fixed-curve-transfer-v1/README.md)

| Test cell | Training minimum halfwidth | Conditional test halfwidth | Marginal voltage readings inside the bands |
| --- | ---: | ---: | ---: |
| 02 | 1.05 mV | (12.349, 12.351] mV | 6/8 |
| 03 | 0.00 mV | (3.135, 3.137] mV | 8/8 |
| 04 | 1.05 mV | (2.349, 2.351] mV | 7/8 |

The table rounds the exact test brackets outward. Test offsets in the
conditional score use the observed voltages, while the marginal bands
use only the training curves, the test current-integral boxes, and the
origin-span cap. All twelve test discharges overlap the fitted charge
range but extend beyond it under some admissible offsets. The analysis
clips predictions to the fitted range. The resulting 24 marginal bands
range from 42.74 to 137.44 mV wide. The 21 readings within these bands
describe compatibility with the charge uncertainty, with no statistical
coverage level attached. [Exact fold fits and predictions](../../../../successors/m50-fixed-curve-transfer-v1/results/study.json)

The largest miss follows the 7.5 A discharge of cell 02. The observed
60 s landmark is 2895.9 mV, while the training curve stays at or below
2883.55 mV throughout its fitted support. At 180 s the same discharge
reads 2921.6 mV against a ceiling of 2917.55 mV. Cell 04's 0.5 A
discharge also falls 0.45 mV below the 180 s marginal band. The earlier
pooled fit reached ±1.05 mV by using all three cells to refit both curves.
[Pooled compatibility result](m50-rest-alignment-findings.md)

The independent audit reconstructs 18,935 logged rows, checks all
24 marginal predictions and verifies 24 feasible voltage values at the
three upper endpoints. The cell splits are disjoint. All three cells
were already used in the earlier Warwick comparison, and this study
fixes one deterministic curve pair per fold. Matched GITT transfer to an
independent campaign and direct starting-SOC measurements remain open.
[Verification](m50-fixed-curve-transfer-verification.json)
