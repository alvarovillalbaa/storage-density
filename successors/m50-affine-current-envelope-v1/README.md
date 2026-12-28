# Exact voltage residuals of an affine current law

Use the [inherited charge-linear discharge profiles](../m50-rate-transfer-v1/README.md)
for nominal 0.5, 2.5, 5 and 7.5 A on each of three LG M50
cells. Match equal logged charge from the first sample and repeat
from the last sample. Keep the entire common support in each case.
[Chen et al. laboratory data](https://zenodo.org/records/4032561)

At each charge depth, test `V(I) = E - I*R` with `R >= 0`.
Neither intercept nor resistance is shared across cells. A symmetric
voltage allowance `e` is sufficient exactly when both conditions hold.

- Every upward voltage difference between two increasing currents
  is at most `2e`.
- For each ordered triple of currents, the middle voltage differs
  by at most `2e` from the line through the outer observations.

For two observations the first bound is sufficient for a nonincreasing
line. For three observations without a slope restriction, the outer-line
deviation has the least possible maximum residual equal to half its
magnitude. The constraints in `(E, R)` are convex strips plus the
half-plane `R >= 0`. By the planar finite intersection criterion, the
two- and three-observation checks suffice for all four observations.
The independent audit also proves feasibility directly through
intersections of the pairwise resistance intervals.

All signed differences are affine between consecutive merged charge
knots, so a uniform allowance need only bound the differences at knots.
Solve the halfspace inequalities within every segment to measure
the exact length of charge failing each diagnostic tolerance. For
constant `R`, each current pair instead requires a common resistance
interval summarized by the largest lower bound and smallest upper
bound across all knots. The intercept may still vary freely.

The voltage allowances are modeled residual thresholds on the logged
curves. The effective current slope includes any correlated test history
and does not estimate an intrinsic ohmic parameter. The charge alignment
is a comparison coordinate. Matching physical stored charge remains open.
