# Boundary-valid global bounds and proof limits

The [v1 derivation](../binary-global-v1/reference.md) defines the unchanged PR
objective, exact decimal plane, parameter card, composition/volume coordinates,
and analytic tails. Here x is the oxygen fraction, w=ln(v/b-1), e=exp(w),
s=sqrt(2), B=P*b/(RT), C=a/(2*s*b*RT), and
L=ln((2+e+s)/(2+e-s)). The objective is

```
F = h(x)-ln(B)-w-C*L+B*(1+e)-1-x*muO-(1-x)*muW
h = x*ln(x)+(1-x)*ln(1-x).
```

Write a=a0+a1*x+a2*x^2, b=b0+db*x, with a0=aW,
a1=2*(across-aW), a2=aO-2*across+aW, b0=bW and db=bO-bW.
The quadratic range is bounded by exact rational endpoint/vertex evaluation
of its lower and upper coefficient polynomials on nonnegative x. This preserves
interval inclusion without the dependency inflation of separate mixing weights.
The log ratio L decreases in w; endpoint evaluations give its range.

For S=2*s*RT, N=a1*b0-a0*db+2*a2*b0*x+a2*db*x^2, and
K=a2*b0^2-a1*b0*db+a0*db^2, direct differentiation gives

```
C'  = N/(S*b^2)       C'' = 2*K/(S*b^3)
B'  = P*db/(RT)       B'' = 0
L'  = -2*s*e/(e^2+4*e+2)
L'' = -2*s*e*(2-e^2)/(e^2+4*e+2)^2
Fx  = ln(x)-ln(1-x)-db/b-C'*L+B'*(1+e)-(muO-muW)
Fw  = -1-C*L'+B*e
Fxx = 1/(x*(1-x))+(db/b)^2-C''*L
Fxw = -C'*L'+B'*e
Fww = -C*L''+B*e.
```

The second channel differentiates the retained, simplified primary expression
using the unchanged v1 interval AD kernel. Its value enclosure is intersected
with the separately evaluated alternate z=1/(1+e) expression. This avoids
differentiating redundant logarithmic terms whose interval dependencies can
obscure convexity. The analytical and AD channels each have to pass a leaf.
They provide different derivative implementations but share arithmetic and
the mathematical identity; neither is an independent library or formal proof.

Monotonicity first reduces a coordinate to its minimizing face if its whole-cell
derivative has one sign. At composition endpoints, unavailable infinite gradient
ends are represented explicitly; no logarithm of zero is evaluated. A finite
upper gradient can still prove a decreasing function on a cell touching zero,
and a finite lower gradient can prove an increasing function near one. Each
face reduction is recalculated by the checker from the original cell.

In the open composition interval h''=1/(x*(1-x)). Its finite lower bound on any
nondegenerate closed cell is 4 when the cell contains one half, otherwise the
value at the endpoint closest to one half. The function is continuous at zero
and one, with 0*ln(0)=0. A lower Hessian inequality valid on interior segments
extends to those endpoints by continuity. Its upper curvature may be infinite;
we do not use a finite upper Hessian there. A nondegenerate composition cell
always has an interior center, even when its boundary touches zero or one.

Suppose whole-cell Hessian diagonals are at least d0,d1 and the absolute mixed
entry is at most c, with d0>0,d1>0 and D=d0*d1-c^2>0. For displacement magnitudes
u,v, Taylor's integral remainder gives a lower quadratic with curvature
`d0*u^2-2*c*u*v+d1*v^2`. Completing that positive quadratic yields

```
F >= F(center) - (d1*g0^2+2*c*g0*g1+d0*g1^2)/(2*D),
```

where gi bounds the absolute center gradient. The one-dimensional face version
uses `F(center)-g^2/(2*d)`. All operations and the determinant positivity test
are outward rounded. Interior cells can additionally use an interval mean-value
bound and a bounded-Hessian Taylor lower bound. The largest valid lower bound
is saved, with the selected derivation and monotone face trace.

The same dyadic a/b composition and c/d volume paths define a complete partition.
FIFO breadth-first traversal prevents unvisited large siblings from being
starved by deep exploration. The split axis has the larger interval variation
score in the failing channels: composition entropy range plus residual-gradient
variation, or w-gradient variation. Axes eliminated in every failing channel
receive zero score; normalized side length breaks an all-zero tie. This policy
affects computation only; coverage and per-leaf bounds establish the claim.
The accepted leaves plus explicit unresolved paths must partition the whole
compact rectangle. Both infinite volume tails use the unchanged v1 inequalities.

Only a fully covered domain permits a supporting-plane certificate at epsilon
0.000001. Then a candidate endpoint upper bound U implies a global model gap
at most epsilon+U for their convex combinations at the constructed conserved
bulk composition, including comparisons to arbitrarily many binary phases.
The serialized candidate states, fixed decimal plane and exact PR parameter
card define that statement. It is not exact coexistence or physical accuracy.

The numerical controls are T1 rational polynomial/geometry checks and T2
invented ideal and attractive PR fluids. For the attractive control b=RT=1,
a=1/2 independent of x, and P=13/14. Multiplication of Fw by
`14*(e^2+4*e+2)` gives `(e-1)*(13*e^2+51*e+28)`.
The second factor is positive for e>0, proving the unique volume minimum at
w=0. Mixing entropy has its minimum at x=1/2. The plane is the bounded value
there, rounded to 40 decimal places; its tiny rounding change is covered by
the authored control tolerance. These invented constants do not evaluate or
calibrate the registered fluids. A deliberately raised plane supplies a negative
point-witness control. Tests also cover complete positive certificates and
rejection of unsupported, malformed or incomplete promotions.

The previous six indeterminate outcomes, 52-55% unresolved area, development
failures and source-family exposure remain part of the lineage. The new method
is an exploratory successor on already exposed conditions, not fresh physical
confirmation. Missing raw repeats, experimental vapor reduction, temperature
scale, independent mixture data and physical model accuracy remain unresolved.
No reaction, other species, kinetics, hardware or operating authority follows.
