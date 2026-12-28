# Test whether any admissible rest-voltage curve transfers

The [fixed-curve study](../m50-fixed-curve-transfer-v1/README.md) fitted the
60 s and 180 s curves on two LG M50 cells at a time. It found that cell 02
needed about 12.35 mV when those curves were locked. Here we allow every
nonincreasing curve up to the inherited droop limit of 64 mV/mAh. We keep
the three original cell folds, both rest delays and all current-integral
boxes. [Warwick source](https://zenodo.org/records/4032561)

For each fold, first lock the training voltage halfwidth at its earlier
minimum. Compare the smallest compatible test halfwidth with the training
charge alignment fixed and with it free. Then lock the test halfwidth at
the inherited GITT reference and measure the smallest compatible training
halfwidth in both arms. The maximum initial spread applies jointly to all
twelve origins. A single terminal charge per discharge serves both delays.

A pair of disjoint voltage bands at a common delay requires the discharge
with the lower band to have greater charge by at least the band gap divided
by the droop limit. Two bands that touch admit equality of voltage and create
no charge-order constraint. Along with the current and origin constraints,
this gives a finite set of lower bounds on charge differences. A positive
cycle excludes each such graph. Feasible charge coordinates yield curves
by taking the largest monotone, slope-bounded lower voltage constraint at
each knot and interpolating between knots.

Every test charge must fall in the training charge hull. For a fixed
alignment, use its two extremes. For a free alignment, consider every
ordered pair of distinct training discharges as possible enclosing points.
The union is exact because actual extreme training discharges give one
such pair, even if all charges coincide. A simpler global lower bound
comes from the training voltage range. Any monotone curve within its
training charge hull stays between the smallest training lower band and
the largest training upper band. The bound applies independently of the
selected alignment and training curve.

The test voltages are used to find a compatible curve and charge witness
for each fold. The witnesses quantify the best possible compatibility
with the earlier training constraints. The folds reuse the archived cells.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_admissible.py seal
python3.12 -B run_admissible.py capture --freeze-sha256 FREEZE
python3.11 -B run_admissible.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.12 -B audit_admissible.py --freeze-sha256 FREEZE --study-sha256 STUDY
```
