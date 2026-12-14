# Four-point positive-spectrum gate

For four equally spaced oriented voltages,write `d=(y0-y1,y1-y2,y2-y3)`.
A positive exponential spectrum induces a nonnegative measure with moments
`d0,d1,d2` on the open interval(0,1). The closed-interval relaxation obeys
`d0>=0,d1>=d2>=0,d0*d2>=d1²`. Conversely,when d1,d2>0,the atom at
`x=d2/d1` has mass`d1²/d2`;an atom at0 carries the remaining nonnegative
mass. When d1=0,all mass can sit at0. This proves the stated closed cone.
It does not turn endpoint atoms into finite positive time constants.

The [Hausdorff moment paper](https://arxiv.org/pdf/1701.04246) was opened on
2026-11-20. It supplies general compact-interval moment-problem context;
the elementary scalar characterization and voltage-box reduction here are
derived explicitly in this repository. No physical validation follows from
that mathematical source.

For a voltage box,replace its first voltage by its upper bound A:only d0
increases. Given u=z1,v=z2,choose the lowest admissible last voltage
`z3=max(D,2v-u)`. This maximizes d2 under`d2<=d1`,so it can only help the
determinant. If that last voltage exceeds its upper bound E or v,the tuple
is impossible. In the D branch the determinant is the concave quadratic
`Q=-u²+uv-v²+A*v+D*u-A*D`. Its Hessian has eigenvalues-1,-3.
Its maximum on a bounded polygon occurs at a vertex,an edge stationary
point,or the interior stationary point`((A+2D)/3,(2A+D)/3)`.
In the other branch d2=d1>=0;the determinant is
`(u-v)*(A-2u+v)`,and the linear inequality`2u-v<=A` suffices and is
necessary when u>v. For u=v it follows already from u<=A. This covers
all degenerate cases without an optimization tolerance.

A fast strict certificate uses`P(r)=d0*r²-2*d1*r+d2>=0`.
Its voltage coefficient L1 norm is`2*(r+1)²`for r in[0,1]. Thus
`P(r)+2*epsilon*(r+1)²<0`refutes every voltage tuple in the box.
Endpoints and the rational stationary ratio`(d1+d2)/(d0+d1)`are
checked when admitted. Linear monotonicity/convexity separators also
use their complete coefficient L1 norms. Passing these fast checks
alone is insufficient;the complete box decision follows.

The three budgets are assumptions about total deterministic voltage
departure,not calibrated noise or source uncertainty. Printed times are
used exactly. A clock rejection has no positive-spectrum disposition.
Closure compatibility is local;neither a global shared curve nor an
equilibrium intercept,RC circuit,chemistry or pack result is inferred.
