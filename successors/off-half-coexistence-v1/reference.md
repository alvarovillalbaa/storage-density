# Coexistence at positive critical stiffness

On the unit interval fix mean composition `m` in `(0,1)` and minimize
over `H1` fields in `[0,1]` with free endpoints. Use the
[inherited functional](../gradient-thresholds-v1/reference.md).

```text
f(c) = c log(c) + (1-c) log(1-c) + w c(1-c)
D[c] = integral f(c) - f(m)
K[c] = integral (c')² / (2 pi²)
excess energy = D[c] + b K[c]
critical b = max(0, sup_nonconstant (-D[c]/K[c]))
```

For positive `b` a minimum exists by the direct method. The bulk
potential is bounded and energy bounds the squared derivative. Compactness
in one dimension gives uniform convergence along a subsequence and weak
lower semicontinuity of the gradient term. By the supremum definition the
uniform field is the unique global minimum for `b` above critical and
a global minimum at a positive critical point. Below critical the
minimum excess is strictly negative. The linear Hessian boundary is
`b_lin = 2w - 1/[m(1-m)]`.

## An admissible ramp with strictly negative excess

By composition reflection reduce to `r=min(m,1-m)<1/2`. The reported
parent interval for the sufficient entropy boundary encloses
`H=2w-kappa(r)` with `kappa(r)=2 log((1-r)/r)/(1-2r)`.
Writing `H_lo` for the lower endpoint gives a positive rational
lower bound `s=(1-2r)H_lo/2` on `f'(r)` when `H_lo>0`.
For `r/2<=c<=r` and `w>2`, `f''(c)<=4/r`. Choose
`delta=min(r/2,s*r/8)`. Then `f'>=s/2` on `[r-delta,r]`.
Set `l=r-delta` and `h=1-r`. Symmetry gives `f(h)=f(r)`
and integration gives `f(l)<=f(r)-delta*s/2).

Let `d=h-l` and let `a=(h-r)/d` be the lower plateau weight of
the two-point mixture with mean `r`. Its bulk saving is at least
`G=a*delta*s/2>0`. Replacing a width `t/2` of each plateau with
a linear transition of width `t` preserves the mean exactly. The
lower bound `f''>=-2(w-2)` bounds the average ramp energy above
the chord average by `A=(w-2)*d²/6`. This follows by applying
convexity to `f(c)+(w-2)c²` and integrating the quadratic chord gap.
For `t=min(a,1-a,G/(2A))`, both remaining plateaus have positive
length and `D<=-G/2`. The derivative is constant on the ramp.
Since `pi>3`, `K<d²/(18t)`. Therefore the profile has strictly
negative excess even at the rational stiffness
`B_ramp=9 G t/d²>0`. It supplies a new lower bound without relying
on a trial restricted to the old endpoint catalog. For the upper
mean reflect the field in composition. The ramp need not be stationary.

## Positive excursion above the local boundary

Let `B` be any accepted lower bound on critical stiffness with
`B>max(0,b_lin)`, and put `A_B=2w-B`. In the admitted off-half
cases `A_B>4` and `A_B*r(1-r)<1`. There is a unique
`p` in `(r,1/2)` satisfying `A_B*p(1-p)=1`.
For a field confined to `[0,p]` at lower mean `r`, curvature
`f''>=-B` on that interval gives

```text
f(c)-f(r)-f'(r)(c-r) > -B*(c-r)²/2    for c != r.
```

The inequality is strict since `f''>-B` in a neighborhood of
`r`. Continuity covers `c=0`, where the curvature itself is
singular. The linear term integrates to zero. Neumann Poincaré
gives `K>=integral (c-r)²/2`. Consequently every nonuniform
field with nonpositive excess at stiffness `b>=B` has a peak
strictly above `p`. Reflection gives a trough strictly below
`1-p` for upper mean. Its excursion toward one half exceeds
`p-r`. Its composition range exceeds this same quantity.

An exact bisection plus the derivative bound `(A_B*x*(1-x))'<=A_B`
gives rational `d_low>0` with `p-r>=d_low`. The mean-zero
representation of `u=c-r` is
`u(x)=integral_0^x t*u'(t)dt - integral_x^1 (1-t)*u'(t)dt`.
Cauchy-Schwarz bounds its square by
`(x³+(1-x)³)*integral(u')²/3 <= integral(u')²/3`.
Since `D>=-(w-2)*integral u²`, nonpositive excess gives
`b K<=(w-2)*integral u²`. Using `pi²<10` yields the strict
variance lower bound `3 B d_low²/[20(w-2)]`.

## Attainment and the critical transition

Take any `B_*` between `max(0,b_lin)` and `B`. The same
curvature result gives positive uniform separation from the constant
field for nonuniform minimizers at `b>=B_*`. Let `b_n` increase
to critical from below with `b_n>=B_*`. Minimizers have negative
excess, uniformly bounded derivative norms and positive separation.
A subsequence converges uniformly and weakly in `H1` to a nonuniform
field. Replacing `b_n` by critical costs at most
`(critical-b_n)*K[c_n]`, which tends to zero. Lower semicontinuity
then makes the limit a minimum at critical. At critical it also
satisfies the stronger bound evaluated at `B`. Immediately below
critical the nonuniform minimizers stay a positive distance from
uniform. Immediately above critical uniform is unique.

Any nonuniform minimum at positive stiffness is strictly interior.
The endpoint clipping and interior mass compensation in the
[mean-half proof](../half-mean-global-v1/reference.md) use only the
singular derivative and an interior mean, so also apply here. The
Euler-Lagrange equation with a constant mass multiplier and zero
endpoint slopes follows by free variation. Stretching one of several
equal monotone segments would preserve the bulk energy and mean and
strictly lower the derivative energy. This rules out extra turns.
Spatial reflection gives a distinct competitor with equal energy,
so at the certified positive critical point there are at least three
minimizers including the uniform field. The residence-time pairing
in the same proof implies that the midpoint of the two turning
compositions lies strictly between the mean and one half for unequal
means. The excursion on the side of one half is the larger one.

Monotone steady states as a function of length and mass are a known
question in one-dimensional Cahn–Hilliard theory. The claim here is a
fixed-mean energy comparison and compactness argument for the declared
logarithmic energy. [Novick-Cohen and Peletier, 1993](https://doi.org/10.1017/S0308210500029747)

The rational certificates check ramp admissibility, bounds and view
joins. They rely on the written continuum argument and inherited
proofs. At `B<=max(0,b_lin)`, existence of a tie at the exact
critical point stays open. The earlier positive half-mean thresholds
have a unique uniform minimum at equality by the accepted mean-half
theorem. The 87 zero thresholds lie outside positive-stiffness
coexistence. A composition jump in a static minimization problem
does not quantify kinetic hysteresis or any physical battery outcome.
