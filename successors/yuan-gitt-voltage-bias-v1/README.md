# Shared charge and voltage offsets between the GITT campaigns

The [campaign comparison](../yuan-gitt-campaign-transfer-v1/README.md)
allows separate charge shifts for the charging and discharging
branches. This successor asks whether a common coordinate shift and
a constant voltage difference can account for both branches of
each cell-type pair. It reuses the published archive through the
400 raw capacity and voltage knots admitted and independently audited
by the campaign comparison. [Yuan and Stein data](https://zenodo.org/records/17201475)

Keep all 168 short-run 30-minute knots that remain supported across
the earlier branch-specific one-pulse shift intervals. A positive
offset translates the long-run query toward greater passed charge
on charge and toward lower passed discharge on discharge. The joint
offset interval is symmetric and uses the smaller of the branch
halfwidths. This sign convention represents an additive shift on
a charge-increasing axis with an equal shift at both branch origins.
It is an assumption about comparisons between branches. Actual
branch-origin displacements may differ.

At each permitted shift, subtract interpolated long-run 30-minute
voltage from short-run 30-minute voltage at each retained knot.
With a free common voltage offset, the smallest remaining absolute
error is half the range of those residuals. The offset subtracted
from the residuals is their midrange. Report the joint minimax value
with the offset fixed at zero and with the offset free. Then relax
each branch to its own charge and voltage offsets and original
charge interval. These two branch fits bound what any joint fit
can achieve on the same observations.

All extrema and offsets are exact fractions. Between charge-knot
crossings the residuals are affine. Their upper and lower envelopes
can change slope only where residual lines intersect. The independent
audit instead checks that no shift makes every pairwise residual
difference strictly smaller than twice the claimed error. It also
checks each attaining shift, bias and pair of active observations.

The 10 mV band is inherited for comparison. Absolute SOC,
instrument offset and specimen identity are unmeasured here.
The archive and parent outcomes were available before registration.
The fitted voltage offsets describe a retrospective sensitivity.
