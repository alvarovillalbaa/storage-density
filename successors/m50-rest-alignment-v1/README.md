# Post-discharge rest alignment across three LG M50 cells

How much voltage allowance is required for shared 60 s and 180 s
nonincreasing voltage curves in the three Warwick LG M50 validation cells?
Use all four complete discharge stages in each published Maccor log.
Each discharge contributes one landmark at each delay. The landmarks are
the first recorded zero-current samples at or beyond the target, timed
from the first sample in the ensuing rest. The recorded overrun cannot
exceed 30 s. [Warwick cell logs](https://zenodo.org/records/4032561)

Start charge integration at the first recorded sample of each discharge.
For each consecutive test-clock interval, bound current by its two recorded
endpoints. Join the discharge and rest through the actual logged boundary.
Use one cumulative charge path for the 60 s and 180 s observations.
Record the resulting interval and the voltage at each selected row.

Test each cell's four discharges separately and pool all twelve. Register
two starting-charge span limits. The common-origin arm sets the span to
zero. The second arm uses the sharp maximum span from the earlier NMC
GITT fit at its minimum attainable tolerance. Preserve the earlier
64 mV/mAh finite droop cap and weak-order relaxation. The previous exact
9.45 mV tolerance is a comparator. Positive-cycle exclusions bound
the new tolerance from below and feasible paths bound it from above.
[NMC GITT threshold](../gitt-rest-voltage-threshold-v1/README.md)

This is a transfer check of the alignment criterion on disjoint cells.
Its curves are fitted to the Warwick readings. The preceding study
observed repeated short discharges within one cell, while the Warwick
readings follow complete discharges. Current, previous heating, elapsed
history and terminal depth remain coupled in this comparison. The voltage
allowance quantifies model compatibility on the recorded rows.

```sh
python3.12 -B run_m50.py seal
python3.12 -B run_m50.py capture --freeze-sha256 FREEZE
python3.11 -B run_m50.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.12 -B audit_m50.py --freeze-sha256 FREEZE --study-sha256 STUDY
```
