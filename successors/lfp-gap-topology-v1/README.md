# Two coexistence gaps in a single LiₓFePO₄ free-energy branch

The regular-solution grid in EN-02 describes a symmetric model at fixed
inventory. Here the benchmark is the intermediate-temperature topology in
Dodd, Yazami and Fultz's proposed LiₓFePO₄ phase diagram. The 260 °C row
crosses heterosite plus disordered solution on the left and disordered
solution plus triphylite on the right, with disordered solution between.
[Figure 6, p. A154](https://authors.library.caltech.edu/records/366zs-pk669)

Use the ideal site entropy `s=x ln(x)+(1−x) ln(1−x)` and one
homogeneous free-energy branch `g/(RT)=s+P(x)`. The polynomial includes
an arbitrary affine contribution, which leaves common tangents and
stability unchanged. For degree at most three,
`x(1−x)g''/(RT)=1+x(1−x)P''(x)` is a polynomial of degree at most three
with value 1 at both ends. Two negative-curvature regions separated
by positive curvature would need four sign changes. Each strict
coexistence interval needs negative curvature, and a point between the
intervals with a supporting tangent cannot sit in a strictly concave
neighborhood, even at an isolated zero of the curvature. Thus no cubic
can support two coexistence intervals separated by a single-phase band.
This argument holds for arbitrary, even temperature-dependent, cubic
coefficients at each temperature.

The [source record](protocol.json) freezes a manual reading of Figure 6 at
260 °C after viewing it. These are graphical anchors and independent
composition tolerances, with neither raw diffraction data nor statistical
errors inferred. The primary box allows ±0.02 in Li fraction at each
anchor, and a narrower ±0.01 box measures reading sensitivity. Each
gap's endpoints are assigned a common tangent.

If `[a,b]` is one gap, the second and third Hermite divided differences
`g[a,a,b]` and `g[a,a,b,b]` must vanish. With two ordered gaps, the
two third differences determine the cubic and quartic coefficients
`p₃,p₄`. The two second differences then give independent values of
`p₂`. A residual interval excluding zero excludes the quartic for the
entire endpoint box. The search bisects the widest coordinate and
retains unresolved boxes when it reaches the registered budget. Log
bounds use the odd-power series with a geometric remainder. The
second divided difference is bounded using the opposite monotonicity of
the two terms of `s`. The third divided difference of `s` is increasing
in every node because `s⁽⁴⁾>0`. These divided-difference monotonicities
follow from their simplex integral representations.

A separate constructive arm solves the four common-tangent constraints
at the central reading using excess degree five, with exact coefficients
defined by the linear equations. Coefficient enclosures and curvature
signs test whether the fitted common tangents also give the global convex
envelope. Positive curvature at all four contacts and negative curvature
inside both gaps force four sign changes. A fifth-degree curvature
numerator with positive endpoints can have no further sign-changing
roots. On each gap the derivative of the excess above its chord then
increases, decreases and increases, with zero at the two contacts. The
excess is positive throughout the open gap. Outside the gaps the original
branch has nonnegative curvature, and joining the contact tangents yields
the convex envelope.

The test compares model forms conditional on the published diagram.
Different excess-entropy forms, coupled occupancies and multiple free-energy
branches fall outside this polynomial bound. The authors report slow
equilibration and their diagram proposes phase boundaries. A construction
at one temperature provides no fitted temperature law, kinetic model,
particle or pack performance claim.
