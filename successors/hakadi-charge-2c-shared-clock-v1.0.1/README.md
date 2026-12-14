# Shared timing error in paired Hakadi charge windows

The two frozen post-2C charging windows come from the attaining pair in the
[independent timing transition](../hakadi-charge-2c-jitter-transition-v1/README.md).
The preregistered comparison holds the starts, 83 two-cell strings, four
2.5 s current averages, static metrology biases, 149 mAh opening allowance
and full 1 W terminal reserve fixed. It evaluates both inherited voltage
cap endpoints.

For marginal shift radius A and common fraction s, each shift is c + d_i,
with |c| ≤ sA and |d_i| ≤ (1−s)A. The possible pairs (u, v) fill the square
|u|, |v| ≤ A restricted by |u−v| ≤ 2(1−s)A. In the reverse direction, a
valid common shift belongs to the intersection of [−sA, sA] with the
two intervals centered at u and v with radius (1−s)A. Each pair of
intervals intersects by the square and strip inequalities, so all three
intersect. The same marginal range applies to each cell at every fraction.

On each piece between shifted sample knots, the signed difference of
two quarter averages is a separable quadratic in (u, v). Extremal
values occur at vertices, stationary points along edges or interior
stationary points. Flat directions can reach a boundary with the same
value. The same calculation gives the intersection of the opening-offset
intervals across the whole timing set. A single offset in that intersection
must meet the 149 mAh budget. The maximum cell voltage is checked across each
entire shifted window union. The terminal-power floor sums Bernstein lower
bounds for the two individual moving means, which suffices for every pair
in the strip. A failing power sample at a feasible common shift excludes
the radius. If the lower bound is inconclusive, the result records the
unresolved gap between attainment and exclusion.

Nested timing sets give monotonicity in A. The search brackets the fixed
pair on a 0.01 ms grid up to 500 ms, with a separate status if the end of
that grid is attained. It also checks the previous exact independent endpoints.
Any allowable pair under the shared model must admit the independent square
with radius (1−s)A. The previous all-start exclusion therefore transfers to
A ≥ 15.7472/(1−s) ms when s < 1 within the inherited requirement envelope.
The continuous certificate and the grid resolution are properties of the
archived trace model.

The audit uses literal integrals and Bernstein controls, and reconstructs
the clipped region's vertices from all pairs of bounding lines before
recalculating its extrema. This study uses deterministic error budgets
with no clock covariance estimate or hardware timing qualification.

## Deviation from the first attempt

The [frozen first attempt](../hakadi-charge-2c-shared-clock-v1/freeze.json)
called a method that exists only on the literal power integrator. It
stopped at the first anchor and emitted no study. Version 1.0.1 uses the
common power-evaluation interface. The protocol, registered inputs and
decision thresholds carry forward. [Failure receipt](../hakadi-charge-2c-shared-clock-v1/results/failure.json)
