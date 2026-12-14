# Predicting LG M50 discharge curves at withheld currents

Use the published LG M50 records from the frozen
[throughput-gap study](../m50-throughput-gap-v1/README.md). Each of three
cells contributes one discharge at each of four nominal currents. The
query trace of a cell is held out at 2.5 A or 7.5 A. The models can use
both anchor traces of that cell at 0.5 and 5 A, and the two other cells'
data at the anchors and the query current.
[Chen et al. records](https://zenodo.org/records/4032561)

All curves use integrated charge removed from the initial logged
discharge sample in Ah. Given local anchor voltages `V_lo(q)` and
`V_hi(q)`, the local prediction is
`V_lo(q) + (I_query - I_lo)/(I_hi - I_lo) * (V_hi(q) - V_lo(q))`.
The transferred correction averages each donor's query voltage minus
its own local prediction. Use the target cell's 5 A trace and the mean
of the two donor query traces as further comparators. Evaluating a
withheld current does not require a separate parameter fit per voltage.

The exact union of the charge knots keeps each predictor affine on
every interval. Integrate absolute voltage error by splitting wherever
the error changes sign. A cutoff is the first crossing at or below the
threshold. For each paired cutoff, the signed energy error is the sum
of the difference in work to the shorter crossing charge and the
endpoint remainder of the longer curve. A missing predicted crossing
is censored at the prediction horizon. The duration before the first
logged sample remains outside the comparison.

Use the [frozen protocol](protocol.json) for support, cutoffs and
scoring. Results are exact rational calculations reported to the
nearest micro-unit, with half-even rounding. The three cells follow a
shared sequence of rates. The voltage response includes all effects
of the archived preparation and history.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 SHA256
```

See the [verification receipt](../../docs/results/2026/11-25/m50-rate-transfer-verification.json)
for the pin.
