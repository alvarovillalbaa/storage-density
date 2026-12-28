# Cross-campaign voltage differences at the same passed charge

The five Yuan and Stein cell-type pairs provide 192 measured
30-minute knots within the matching long-run charge hull. At
these knots the difference between the two 30-minute readings
exceeds **10 mV in 42 cases**. The additional relaxation from
30 minutes to three hours in the long run exceeds 10 mV in 12.
The first component is larger in magnitude in **125 of 192**
comparisons. [Archive and methods](https://zenodo.org/records/17201475)

| Comparison at common recorded throughput | Cases above 10 mV | Largest magnitude |
| --- | ---: | ---: |
| Short versus long campaign at 30 minutes | 42 | 295.04 mV |
| Long campaign from 30 minutes to three hours | 12 | 96.11 mV |
| Short campaign at 30 minutes versus long campaign at three hours | 47 | 340.47 mV |

Charge is the sum of recorded pulse capacities since the start of
each polarity. The comparison interpolates only inside the long-run
support. The largest cross-campaign difference occurs after the
last short-run discharge pulse of type 1454. This is an end-of-range
result. Eight short-run knots lack long-run support at zero shift.

Holding 168 interior comparison knots fixed, allow one common
origin offset of up to the smaller first pulse's recorded capacity
per type and polarity. In eight of the ten comparisons this brings
every retained knot within 10 mV of the other campaign's 30-minute
voltage. The exception is type 1454 in both directions. Its exact
minimax discrepancies are about **16.03 mV on charge** and
**13.77 mV on discharge**. Before shifting the same interior knots,
the maxima were 35.40 mV and 77.01 mV. The attaining long-run query
offsets are about −1.7333 mAh and +1.3333 mAh respectively.
[Exact rational results](../../../../successors/yuan-gitt-campaign-transfer-v1/results/study.json)

The audit reconstructs the charge and voltage knots from all ten
CSVs and verifies each attaining offset. It also rules out any
strict improvement on every interval between charge-knot crossings.
The analysis describes recorded campaigns matched by filename type
and relative throughput. Identified specimens, initial SOC,
instrument accuracy and controlled test ordering remain open before
the difference can be attributed to the rest duration.

[Frozen method](../../../../successors/yuan-gitt-campaign-transfer-v1/README.md) ·
[First within-rest study](yuan-gitt-rest-delay-findings.md)
