# Global equilibrium at mean composition one half

Use the closed one dimensional regular-solution model on the unit interval.
Write `u=c-1/2` and subtract the uniform energy. The admissible class consists
of `u in H1`, `|u| <= 1/2` and `integral u = 0`, with free boundary values.

```
E_b[u] = integral [V_w(u) + b*u_s^2/(2*pi^2)],  b > 0
V_w(u) = f_w(1/2+u) - f_w(1/2)
f_w(c) = c*ln(c)+(1-c)*ln(1-c)+w*c*(1-c)
```

At `b >= 2(w-2)`, the uniform field uniquely minimizes the energy. At
`0 < b < 2(w-2)`, exactly two reflected monotone profiles minimize it. They
are the fundamental profiles of the accepted antisymmetric class theorem.
This extends that theorem to the full class of admissible fields. The proof
also covers stiffness below the universal reflection projection gate.

## Interior regularity of a minimizer

Existence follows from the direct method. The potential is continuous and
bounded on the closed constraint interval. Positive gradient energy bounds
the derivatives of a minimizing sequence, and compactness in one dimension
gives a uniformly convergent subsequence. Range and mass pass to the limit,
and the gradient term is weakly lower semicontinuous.

Every minimizer stays strictly inside `(-1/2,1/2)`. To see this, suppose the
continuous representative touches `1/2`. Continuity and zero mean give an
interior interval on which the representative is separated from both
obstacles. Fix a smooth nonnegative bump of integral one supported there.
Clip at `t=1/2-epsilon` and add the removed integral `d` times this bump.
For small epsilon the support is disjoint from the clipped set, the bump
stays within the range constraint, and `0<d<=epsilon`. Clipping removes
gradient energy and saves at least `d*inf_(t<v<1/2) V_w'(v)` in bulk energy.
The infimum tends to positive infinity. On the bump support the potential
change is bounded by a constant times `d`, and so is the gradient change
by Cauchy–Schwarz and the bound on `d`. This contradicts minimality. Apply
the same argument to `-u` for the other obstacle. Compactness then supplies
a positive distance from both obstacles for this particular minimizer.

Mean-constrained first variation, followed by integration by parts with free
boundary variations, gives a smooth solution of

```
(b/pi^2)*u_ss = V_w'(u)-mu,   u_s(0)=u_s(1)=0.
```

Here `mu` is a constant Lagrange multiplier. The distributional equation
first gives a continuous second derivative in the interior, extending to the
boundary. Integration by parts with arbitrary traces and the same multiplier
then gives the two derivative conditions.

## A minimizer traverses a single monotone segment

For a nonconstant solution, each zero of the derivative has nonzero second
derivative by uniqueness of the autonomous ODE. The turning points are
isolated, including at the endpoints, so there are finitely many. Uniqueness
under time reversal at each turn makes consecutive segments alternating
reflections of the first. Each has the same length and same integrals of
composition, potential and squared derivative. If there are `n>1` segments,
let `v(s)=u(s/n)` on `[0,1]`, stretching the first segment. Then `v` has the
same mean, range and potential integral. Its gradient integral is `1/n^2`
of that for `u`. The strict energy decrease rules out such a minimizer.

## Pairing the residence times forces symmetric endpoint compositions

Let `l<r` be the turning values of the monotone profile and let `L` be the
secant line of `V_w` on `[l,r]`. The first integral and the two turning points
give `mu=L'` and

```
D(t) = V_w(t)-L(t) > 0 for l<t<r
(b/(2*pi^2))*u_s^2 = D(u).
```

Composition values have spatial residence density proportional to
`D(t)^(-1/2)`, for either orientation. Turning points are simple, so the
singularities at both endpoints are integrable. Put `m=(l+r)/2`, `a=(r-l)/2`
and `h(x)=V_w(m+x)-V_w(m-x)`. For `0<x<a`,

```
h''(x) = V_w''(m+x)-V_w''(m-x)
       = 64*m*x / [(1-4*(m+x)^2)*(1-4*(m-x)^2)].
D(m+x)-D(m-x) = h(x)-(x/a)*h(a).
```

The denominator is positive. When `m>0`, strict convexity and `h(0)=0`
make the last difference strictly negative. Pairing `m+x` and `m-x`
in the residence integral shows that the mean exceeds `m`, since the
weight on `m+x` is strictly larger. When `m<0` the inequality reverses
and the mean is below `m`. Zero mean therefore forces `m=0`. Then `mu=0`,
and the even residence density on `[-a,a]` gives `u(1-s)=-u(s)` by the
monotone travel law. This argument applies to actual stationary solutions
even though an arbitrary field can lose energy when its even component is
retained. The two variational questions have distinct feasible sets.

For an algebraic control, the term `V(t)=t^4` contributes exactly
`-8*m*x*(a^2-x^2)` to the paired secant difference. The quadratic part cancels.
The identity above establishes the sign for the full logarithmic potential
without a truncated polynomial approximation.

## Classification and a strict energy comparison

Apply the accepted fundamental uniqueness theorem to the antisymmetric
profiles. The threshold and its equality case also follow from the entropy
series and mean-zero Poincaré inequality. For `b >= 2(w-2)`, the lower energy
bound has a nonnegative quadratic term and a strictly positive fourth-order
term for any nonzero field. For `0<b<2(w-2)`, use `g=2(w-2)-b` and the admissible
trial `u(s)=sqrt(q)*cos(pi*s)` with `q=min(1/16,g/16)`.

The exact quadratic contribution is `-g*q/4`. Pointwise bounding the entropy
terms of degrees at least four gives a remainder at most
`(4/3)*q^2/(1-4*q) <= g*q/9`. The energy is therefore at most `-g*q/8 < 0`.
For an interval `[b_lo,b_hi]` entirely below threshold, use `g=2(w-2)-b_hi`
in the same construction. This yields a strict common upper bound on the
minimum relative to uniform and resolves the mathematical sign for the six
legacy profiles whose numerical intervals straddle zero. Those original
intervals are retained as numerical evidence.

For a finite job, the exact stiffness is still the old integral-defined
value. Every original enclosure is reused. The separate audit joins all jobs
to their frozen parents and checks the bounds with exact rational arithmetic.
It does not re-integrate period enclosures. The independent sign at a turning
pair is checked via the positive denominator and the factored numerator.

The functional context is described by [Burch and Bazant's intercalation model](https://arxiv.org/html/0906.3869v1).
An earlier finite-interval variational study is identified by the
[Carr, Gurtin and Slemrod bibliographic record](https://researchportal.hw.ac.uk/en/publications/structured-phase-transitions-on-a-finite-interval/).
The reference above gives the derivation for this closed functional. The
scope is positive stiffness and mean one half. Physical parameters, kinetics,
unequal means and implications for usable pack energy require other evidence.
