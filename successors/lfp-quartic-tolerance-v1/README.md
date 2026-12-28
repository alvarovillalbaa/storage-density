# Smallest contact displacement that admits a quartic free energy

This successor revisits the unresolved quartic cases in the
[first study](../lfp-gap-topology-v1/README.md). It retains Figure 6's
260 °C reading and the independent absolute tolerances on the four
contacts. The first attempt's box search and outcome stay frozen.
The numerical design here follows exploratory evaluation of the old
residual at box corners and along equal downward shifts. It is a
certificate on the same graphical inputs.
[Dodd, Yazami and Fultz](https://authors.library.caltech.edu/records/366zs-pk669)

Write `g/(RT) = s + p₂x² + p₃x³ + p₄x⁴`, with affine terms dropped.
For contact pairs `a < b < c < d`, let `A_L = s[a,a,b]`,
`D_L = s[a,a,b,b]` and define the right pair similarly. Set
`u = c−a`, `v = d−b`, `k = c−b`, and `t = (u+v)/2 + u k/(u+v)`.
The difference between the two requirements for `p₂` is

```text
R = A_L − A_R + (2u+v−t)D_L + t D_R .
```

In the original common-tangent constraints,
`p₄ = (D_L−D_R)/(2(u+v))` and `p₃ = −D_L−2(a+b)p₄`.
Substitution gives the stated expression without reintroducing
the same uncertain endpoints through separate coefficient fits.

To bound the partial derivatives of `R`, differentiating a
divided difference with a repeated node adds a copy of that
node and multiplies by its multiplicity. For example
`∂a D_L = 2 s[a,a,a,b,b]`. The simplex integral for divided
differences bounds order-three entropy differences by moving
both nodes in the same direction, because `s⁽⁴⁾ > 0`. For
order-four differences use each entropy component separately.
The fourth derivative of `x ln(x)` decreases and that of
`(1−x) ln(1−x)` increases. The signs remain valid at repeated
nodes by continuity. Rational log series enclose the scalar
differences and the interval operations enclose each partial.

First prove that `R` increases with a, c and d throughout the
largest registered contact box. Fixing those contacts at their
lower faces then reduces the minimization to b. Certify the
b derivative on a box containing all such faces swept between
the two registered radii. If both certificates pass, the
minimum is attained at the corner with all four contacts shifted
down by the radius. If the two corner residuals have opposite
signs, directed bisection encloses the unique zero. Smaller
radii than the lower registered radius are nested in that
excluded box.

A zero of the residual gives simultaneous chord tangency.
The protocol also requires positive curvature at the four
contacts and negative curvature between each pair at its
midpoint. The quartic curvature numerator has degree at most
four and is positive at x=0 and x=1. The six test signs force
exactly four sign-changing roots, all inside the two candidate
gaps. Consequently the homogeneous free energy is convex on
the three remaining intervals. Within each gap the excess
above the common tangent is positive, as follows from the
increase, decrease and increase of its first derivative and
its zero values and derivatives at each end. Replacing the
gaps by the chords gives the global convex envelope.

The radius pertains to exact common tangency for a single
ideal-entropy branch and the retained nominal reading. The
paper's phase boundary and the radius have different meanings.
The radius is a composition perturbation under the model, with
no statistical or metrological interpretation.
