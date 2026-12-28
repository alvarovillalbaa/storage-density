# Transfer fixed finite-rest curves across Warwick cells

Fit the 60 s and 180 s curves on two Warwick LG M50 cells and evaluate
the remaining cell. Repeat for each of the three cells. Each fold trains
on eight full discharges. Both delays from a test discharge share a charge
coordinate because the archived current is zero between them. The inherited
finite droop cap is 64 mV/mAh and the inherited maximum relative origin
span is about 25.790063 mAh. [Warwick source](https://zenodo.org/records/4032561) ·
[Earlier pooled fit](../m50-rest-alignment-v1/README.md)

Train at the smallest admissible voltage halfwidth. Select the
componentwise maximum of the graph's origin potentials to fix one
minimum-spread training charge alignment. At each resulting charge knot,
use the largest lower bound implied by the training voltage bands,
monotonicity and finite droop. Linearly interpolate between the knots.
Both fitted curves stay fixed throughout the held-out evaluation.
Other admissible fits may have different predictive behavior.

For each test discharge, combine its current-integral interval with
the origin interval allowed by the fixed training offsets. Report full,
partial or absent charge support. Report the voltage range for both
delays on the supported charge interval, before using the observed test
voltage. Each range is a marginal prediction. Its width includes the
registered freedom to vary starting charge and integrated current.

Separately, invert both fixed curves at a common voltage halfwidth and
intersect the admissible charge intervals. Subtract the current-integral
box to obtain an interval of starting offsets for each test discharge.
To fit all four discharges jointly, the maximum lower offset bound must
be at most one span above the minimum upper bound, including the fixed
training offsets. A witness chooses one offset per discharge and one
charge shared by both delays. The smallest attainable halfwidth is
enclosed by exact rational bisection and excludes extrapolation. This
second score conditions on the observed test voltages to infer offsets.

These partitions are disjoint by cell. All three cells were already used
in the prior exploratory study. The result describes this retrospective
transfer of one deterministic curve per delay under the stated bounds.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_fixed.py seal
python3.12 -B run_fixed.py capture --freeze-sha256 FREEZE
python3.11 -B run_fixed.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.12 -B audit_fixed.py --freeze-sha256 FREEZE --study-sha256 STUDY
```
