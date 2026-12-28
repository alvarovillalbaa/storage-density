# Mass-conserving finite witnesses for the remaining coexistence cases

The [preceding grid](../optimized-composition-offset-v1/README.md)
retains two open stiffness targets up to complement and periodic
scaling. This successor seeks explicit lower-energy profiles for
both under the unchanged [regular-solution functional](../finite-gradient-v1/reference.md).
The one-dimensional model belongs to the square-gradient treatment
of composition variation. [Cahn and Hilliard](https://doi.org/10.1063/1.1744102)

For each fixed interaction and mean, start from the existing frozen
profile plus four declared ramp profiles. Use a common uniform mesh
and preserve each starting profile's knots. For piecewise affine
composition with the fixed mean, let `D` be the bulk excess and `J`
the integrated squared derivative. If `D < 0`, the target stiffness
where this field ties uniform is `−2π²D/J`. Maximizing that quotient
helps find a witness that beats uniform over a larger stiffness range.

At each relaxation step, the gradient of excess energy at the current
quotient gives the ascent direction after sign reversal and positive
scaling. Apply the inverse of the one-dimensional stiffness matrix plus
the lumped mass matrix as a preconditioner. Project the direction to the
fixed-inventory plane using the same preconditioner and line search
within the composition interval. This floating-point search proposes
profiles. At its end, round the nodal values and restore the exact
rational mean by a uniform shift, followed by shrinking toward the
mean only if needed to keep every composition in [0,1].

The certificate integrates the exact piecewise affine field with
directed logarithm and π intervals. It records negative energy or an
unresolved outcome at the target. For the periodic case, reflect the
half-length free profile to close the cycle. This leaves its bulk
integral unchanged and multiplies its integrated squared derivative
by four. The slot inventory and the complement are audited explicitly.
The best proof is a lower bound from an explicit profile. A global
minimizer, stationarity, material coefficients, and kinetics remain
separate questions.
