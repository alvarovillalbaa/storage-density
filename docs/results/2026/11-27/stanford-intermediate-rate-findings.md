# Measured 2C discharges change the cold power and surface-rise frontier

All six LG INR21700-M50 specimens sustain a **300 W/kg floor
for 60 seconds at 5 °C** on the measured 2C traces. The group
needs a **2.72726 K** surface-rise allowance under the
registered adverse reading offsets. The 1C and 3C frontiers
required **5.22437 K** at the same power and dwell. At a fixed
5 K allowance, adding 2C raises the common-rate power ceiling
from **259.09 to 498.24 W/kg**.
[Exact frontier](../../../../successors/stanford-intermediate-rate-v1/results/study.json) ·
[Earlier comparison](stanford-electrothermal-frontier-findings.md)

The new extract adds 57,771 step-5 samples from 36 original
workbooks. The published SHA-256 and byte length match every
workbook. Two readers agree on every extracted row. The six
release-folder indexes also match the hashes, sizes and
retrieval URLs of the 72 original 1C and 3C workbooks.
[Intake record](../../../../successors/stanford-intermediate-rate-v1/source-readback.json) ·
[Stanford version 2 dataset](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Commercial cohort | Chamber | Common-rate 60 s power ceiling at 5 K before and after adding 2C |
| --- | ---: | ---: |
| A123 ANR26650m1-b | 5 °C | 100.18 → 100.18 W/kg |
| Panasonic NCR18650B | 5 °C | 231.01 → 231.01 W/kg |
| LG INR21700-M50 | 5 °C | 259.09 → 498.24 W/kg |
| A123 ANR26650m1-b | 25 °C | 99.77 → 99.77 W/kg |
| Panasonic NCR18650B | 25 °C | 687.34 → 687.34 W/kg |
| LG INR21700-M50 | 25 °C | 721.95 → 721.95 W/kg |

These are rounded boundaries under adverse reading offsets.
At 25 °C, adding 2C lowers the required rise allowance for
300 W/kg from 4.82683 to 2.24532 K for Panasonic and from
4.68495 to 2.33689 K for LG. Its 2C boundaries in those cohorts
are open because their first touch precedes 60 s. Across the
five dwells and three sensing arms, 2C changes 43 of 90 complete
common-rate frontiers.

The arithmetic midpoint of the 1C and 3C metrics reproduces the
observed 60 s pass or fail at 300 W/kg and 5 K for all 36 matched
conditions in each sensing arm. Only 23 measured 2C conditions
pass in each arm. The separate nominal energy comparison to
3.0 V has a mean absolute midpoint error of **1.173 Wh**.
Its largest error is **5.737 Wh** for A123 specimen 2 at 25 °C.
That 2C trace first touches 3.0 V at 23.605 s with **0.100 Wh**
delivered. The matched 1C and 3C traces deliver 5.839 and
5.836 Wh before the same cutoff.
[Measurement method](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/) ·
[Verification](stanford-intermediate-rate-verification.json)

The comparison covers these specimens, fixed-current discharges,
surface readings and listed cell masses. The cause of the early
A123 voltage contact, calibrated uncertainty, core temperature,
variable-current operation and pack validation remain open.
