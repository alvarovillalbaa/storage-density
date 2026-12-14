# Minimum reading allowance for a single thermal state

The [three-rate Stanford extract](../stanford-intermediate-rate-v1/README.md)
supplies labeled 1C, 2C and 3C discharges in two chamber
settings for the same eighteen commercial cells. Fit
temperature at nine equally spaced readings from 0 to
240 seconds after the first recorded discharge sample.
The [earlier anchor study](../stanford-thermal-anchor-v1/README.md)
fixed two readings and checked a later target at 3C.
Here every grid value can move within the same absolute budget.

On the regular grid the model is affine in
`S_j(x) = 1 + x + ... + x^(j-1)`, with `S_0 = 0` and
`x = exp(-30 / tau)`. The coefficient on the first
increment may be signed. The two closed limits describe
an immediate plateau and a straight line. The error for
a fixed retention is half the largest vertical departure
of a middle reading from the chord between two others in
these transformed coordinates. Each triple is a lower
bound because the middle reading and the chord can each
move by at most the uniform allowance. The bound suffices:
every triple of the strips on intercept and first increment
intersects, so all strips intersect. Equivalently, the pairwise
increment bounds have a common value, after which an
intercept can be selected. At zero retention the post-initial
readings share one ordinate and the same formula takes its
continuous limit.

For a triple of indices `i < j < k`, the chord weight is
`(1 + ... + x^(j-i-1)) / (1 + ... + x^(k-i-1))`. That
weight decreases with retention because the extra higher
powers in the denominator grow faster in relative terms.
Orient each residual by the sign of the outside readings'
difference. The result increases with retention. The maximum
of these oriented residuals increases and the maximum of
their negatives decreases. Their intersection or a boundary
of the retention domain encloses the global minimum. Every
upper bound has an explicit trajectory. The independent
audit uses the closed geometric formula and directly checks
the residuals on that trajectory.

The observations describe thermocouple readings at the cell
surface. Per-trace fits test the model family on the recorded
grid, including interpolation under the declared assumptions.
The source campaign alone supplies all three rates.
[Published data and methods](https://data.mendeley.com/datasets/kxsbr4x3j2/2)
