# Transfer of cold and high-rate energy corrections across cells

At 5 °C, labeled 3C and a 3.0 V cutoff, the median correction from
other cells of the same commercial model reduced pooled mean absolute
error from **1.474 to 1.365 Wh** over 18 cells. It slightly increased
error for Panasonic, so it failed the registered requirement to
improve every model. The correction estimated from the two other
models gave **1.272 Wh** at 3.0 V and improved each model's nominal
mean. It showed no guaranteed individual improvement at that cutoff
when the effective cutoffs varied by ±25 mV. [Frozen protocol](../../../../successors/stanford-temperature-rate-transfer-v1/protocol.json) · [Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Group at 3.0 V | Cells | Additive MAE (Wh) | Same-model MAE (Wh) | Other-model MAE (Wh) |
| --- | ---: | ---: | ---: | ---: |
| A123 ANR26650m1-B, LFP | 6 | 1.945 | 1.648 | 1.706 |
| Panasonic NCR18650B, NCA | 6 | 0.522 | 0.532 | 0.502 |
| LG INR21700-M50, NMC | 6 | 1.956 | 1.914 | 1.609 |
| All | 18 | 1.474 | 1.365 | 1.272 |

## Cutoff dependence

| Cutoff (V) | Additive MAE (Wh) | Same-model MAE (Wh) | Other-model MAE (Wh) | Guaranteed individual gains, same / other model |
| --- | ---: | ---: | ---: | ---: |
| 2.7 | 2.168 | 1.327 | 1.123 | 10 / 11 |
| 3.0 | 1.474 | 1.365 | 1.272 | 2 / 0 |
| 3.2 | 0.795 | 1.022 | 0.875 | 0 / 0 |

At 3.0 V, the same-model correction improves 11 cells and worsens
four at the nominal cutoff. The other-model correction improves 10
and worsens five. The worst absolute error remains 4.938 Wh in both
cases. At 2.7 V, both corrections leave two cells strictly worse
across the offset box. At 3.2 V, same-model transfer is strictly
worse on three A123 cells. [Per-cell predictions and exact bounds](../../../../successors/stanford-temperature-rate-transfer-v1/results/study.json)

## Method and scope

Each forecast starts with the test cell's observed cold-only,
high-rate-only and warm 1C energies. It adds the median correction
from complete four-condition donor records after scaling by the
published rated Ah. Every fold reserves its test cell's combined
5 °C and 3C outcome for scoring. The offset comparison uses
the same additive estimate and observed energy in both arms and
retains exact paired error bounds over the energy box. The audit
reconstructs all 108 donor folds and checks 1,447 vertices of
the piecewise affine error regions. [Test campaign and nominal capacities](https://pangea.stanford.edu/ERE/pdf/OnoriPDF/Journals/57.pdf) · [Verification](stanford-temperature-rate-transfer-verification.json)

The comparison uses three commercial models from one campaign and
requires three reference discharges of the test cell. Manufacturer,
format and design differ alongside cathode chemistry. The modeled
cutoff offsets are a sensitivity analysis. Transfer to a new lot,
different duty cycles and installed pack performance remain open.
