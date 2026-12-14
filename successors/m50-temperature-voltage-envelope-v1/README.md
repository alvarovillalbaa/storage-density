# Can a temperature term reconcile four LG M50 discharge curves?

The [current-only study](../m50-affine-current-envelope-v1/README.md)
found a nonzero voltage gap across four discharge rates. Keep its
three cells, nominal rates and two passed-charge alignments. Add one
term `beta * theta` to the nonincreasing affine current law. The
logged cell temperature and the difference between cell and chamber
temperature enter in separate arms. Both use a constant coefficient
over charge, estimated once per cell or shared across all cells.
[Chen et al. archived test data](https://zenodo.org/records/4032561)

Correct the observations by subtracting `beta * theta`. For each
merged charge knot, the inherited pair-rise and triple-deviation
conditions bound the error by finitely many affine functions of
`beta`. Each expression is affine in charge between knots at any
fixed coefficient. The continuous bound therefore uses only knots.
Take the upper hull of all affine functions of the coefficient and
minimize it on the whole real axis or on the diagnostic ±5 mV/K box.
Sharing the coefficient joins the constraints without sharing the
cell-specific intercept or effective resistance.

Retain the full common window. For a second comparison, restrict it
to the part before every trace's first 3.0 V contact. With charge
counted backward from each last sample, this cuts off the small
remaining-charge end of the shared window. The 10 mV target applies
to the largest absolute terminal-voltage discrepancy.

The audit independently reads both temperature channels and checks
the pairwise feasible resistance interval at every retained knot.
Tight resistance inequalities give supporting slopes that exclude
a smaller error over the allowed coefficient interval.

Use `python3 -B run_temperature.py replay --freeze-sha256 SHA --study-sha256 SHA`
with the recorded pins. Run the independent `audit_temperature.py`
with the same flags. The temperature coefficient is a fitted
terminal-voltage term under the recorded test order. It includes
any covarying history effects. Local thermodynamic sensitivity
and transfer to new tests require separate measurements.
