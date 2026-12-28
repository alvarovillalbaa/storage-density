# Quartic excess entropy for the two LiₓFePO₄ reference branches

Keep the reference Gibbs free energies at 260 °C and the same graphical
closure bands from the [cubic shape study](../lfp-excess-entropy-shape-v1/README.md).
The temperature correction is `(T−T₀)(a x²/2 + b x³/6 + c x⁴/12)/T₀`
in `g/(RT₀)`. Put `p(z)=z(1−z)`, `N=B−1` and
`W=1+p(a+bz+cz²)`. Require strictly positive `W` on the composition
domain. Then warming preserves supporting points, so gaps shrink inside
their initial intervals and close at the last negative curvature.

At a Li-poor closure `x` and `T`, set `H(z)=a+bz+cz²`. Zero curvature
and zero derivative determine `v=H(x)` and `m=H'(x)` from
`F_T(z)=(T₀ N(z)/(T−T₀)−1)/p(z)`. In the shifted basis,
`H(z)=v+m(z−x)+c(z−x)²`. A Li-rich gap that closes at or after 276 °C
requires at least one `y` in its original gap where
`H(y) ≤ F_276(y)`. This bounds `c` from above and yields an upper bound
for `W(0.53)`. For fixed `(x,y)` that bound is affine in `1/(T−T₀)`.
Tile both composition intervals and test the two endpoint temperatures.
The audit reverses the inequality by deriving a lower bound for `c`
from positive `W(0.53)` and requiring the rich gap to close earlier.

For the constructive quintic branch, choose the registered Li-poor
target and use a fixed Li-rich mesh to select the quadratic coefficient
at the target Li-rich temperature. Round the coefficients as specified.
Certify the resulting continuous warming curvature and actual closure
points over both full original gaps.

At 300 °C the calculation encloses exactly two curvature roots and
brackets one common supporting tangent. For each of two trial slopes,
locate the stationary point in each outer strictly convex branch.
An opposite ordering of the tilted free energies gives a supporting
tangent at one intermediate slope. Monotonicity of the outer minima
then encloses both coexistence compositions. The plotted 300 °C contacts
are checked after coefficient selection and supply a graphical comparison
from the same paper. [Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)
