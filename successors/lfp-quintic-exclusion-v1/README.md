# A continuous exclusion test for quintic LiₓFePO₄ excess entropy

The test uses the two previously frozen 260 °C reference laws and the
temperature-linear excess-entropy model. It covers the inherited graphical
bands for both critical compositions and temperatures. The original cases
use both Figure 6 contact bands. One additional case lowers the upper
contact floor to probe the distance from the registered quintic witness.
[Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669) · [Earlier witness](../lfp-entropy-quintic-margin-v1/README.md)

Let `R(s)=1/s+1/(1−s)` be the ideal-site curvature, and let
`G(s)=R(s)+P''(s)` be the normalized curvature of the frozen reference.
If the closures occur at `x,y` and temperatures `T_L,T_R`, the curvature
and its composition derivative vanish at each corresponding closure.
At 300 °C the model therefore has curvature
`(1+δ)(R−H[R])+α_L H_L[G]+α_R H_R[G]`, where `δ=(300−260)/533.15`
and `α_i=1−(300−260)/(T_i−260)`. The subscripts distinguish the two
Hermite interpolation contributions through value and derivative at each
node. The unknown correction to the 300 °C ideal-site curvature is cubic,
so those four conditions determine it. This includes all corrections of
degree at most five in free energy.

The warmer isotherm's curvature must be greater than the reference
curvature at every composition. Apply that necessary condition at the
registered probes. On each apex cell enclose the three affine coefficients
in `α_L, α_R` by fixed-point outward integer arithmetic. The temperature
bands give `α_L>0` and `α_R<0`. Use the ends of the intervals that
maximize the linear function on this sign rectangle and clip by the
resulting halfplanes using exact rational vertices. The retained polygon
contains every admissible pair of temperature factors for that apex cell.

At the upper contact floor `b`, write the tangent remainder as
`M(a,b)=g(a)−g(b)+(b−a)g'(b)` in units of `RT₀`. Compute it as
`∫[a,b](s−a)g''(s) ds`. The polynomial integrals are exact, and the ideal
integral is enclosed by a certified logarithm. Its derivative in `a` is
`−∫[a,b]g''(s) ds`. Its derivative in `b` is `(b−a)g''(b)`. Thus a
positive lower bound over the whole lower contact band at the floor,
together with positive curvature through the whole upper contact band,
excludes all common tangents in the pair of bands.

Center the intervals over each apex cell. For the derivative of a
Hermite interpolant with respect to a moving node, the value and first
derivative at the fixed node stay zero. At the moving node the value is
zero and the slope is the target's second derivative minus the
interpolant's second derivative. For the ideal term, the interpolation
defect has the explicit factor
`(s−x)²(s−y)²·[1/(x²y²s)+1/((1−x)²(1−y)²(1−s))]`.
Unresolved cells remain in the outcome with exact coordinates.
