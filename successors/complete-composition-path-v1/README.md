# Interface energy over the full composition span

The study retains the one-dimensional [regular-solution functional](../finite-gradient-v1/reference.md),
the ten complementary pairs with interval-valued thresholds, and all
previous lower-energy profiles. The [predecessor](../composition-path-v1/README.md)
charged the transition from the observed mean to the maximum possible
composition. Here each continuous nonuniform field is classified by
its minimum and maximum. At fixed mean `m`, its minimum is below
`m` and its maximum is above `m`.

If the minimum is in `[a,d]` and the maximum is in `[p,q]`, the field
takes values only in `[a,q]` and crosses the entire interval `[d,p]`.
Use an affine tilt and a constant offset `A ≥ 0` to make the potential
`H(z) = f(z) − f(m) − t(z−m) + A` nonnegative on `[a,q]`.
At fixed mean the tilt integrates to zero. Completing the square and
using a primitive of `sqrt(H)` along the path between the extrema gives

```text
E_b[c] − f(m) ≥ 2 sqrt(b / (2 π²)) ∫[d,p] sqrt(H(z)) dz − A.
```

This use of the gradient–potential inequality covers continuous
`H¹` profiles. The two extrema may occur in either spatial order.
[Square-gradient free energy](https://doi.org/10.1063/1.1744102)

On each composition cell the lower tangent with the uniform curvature
remainder from the predecessor is concave. Its chord provides an
affine lower enclosure after directed rounding. Choose the shift
from the least enclosed endpoint on the admissible span, round down
the square roots at both endpoints, and integrate their chord.
Concavity of the square root makes this a lower enclosure of the
transition integral. The calculation keeps the predecessor's mesh,
adding only the sixteen equal minimum-bin divisions between zero and
the mean. The registered tilt slopes are unchanged. Where the
predecessor's peak-only certificate is stronger, keep it.

The calculation also checks the updated quadrature on the same refined
mesh while treating the full minimum range `[0,m]` as one bin.
Comparing that control with the minimum-bin grid isolates what the
additional span information contributes. The independent audit
reconstructs both covers using a separate logarithm implementation
and verifies the lower bounds on the transition integrals. The
exact factor of four between free and periodic stiffness carries over.

These are static, dimensionless coexistence bounds. Material-specific
gradient coefficients, transient nucleation and cell performance
require separate evidence.
