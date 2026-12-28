# From a Gibbs bound to enclosed model phase compositions

This study retains the binary PR objective F(x,w), fixed decimal chemical-
potential plane, x=oxygen mole fraction and w=ln(v/b-1) from
[global v2](../binary-global-v2/reference.md). At fixed T, external P and total
amounts of the two nonreacting species, a finite phase configuration has
dimensionless objective sum_i alpha_i*F(x_i,w_i), with alpha_i>=0,
sum_i alpha_i=1 and sum_i alpha_i*x_i=z. The alpha weights are fractions of
total moles, not mass or physical volume. The affine reference plane cancels
at fixed z. H2 is absent. Total physical volume is free in this T/P ensemble.

The mathematical background for positive Hessians and supporting hyperplanes
is available in Stanford's primary [convexity lecture](https://see.stanford.edu/materials/lsocoee364a/transcripts/ConvexOptimizationI-Lecture03.html)
and [supporting-hyperplane lecture](https://see.stanford.edu/materials/lsocoee364a/transcripts/ConvexOptimizationI-Lecture02.html).
The interval implementation and phase argument below are derived here. Those
lectures do not validate the PR parameter card or this implementation.

## Anchored lower bounds without assuming an exact stationary point

For an exposed parent guide c and a target rectangle B, form their convex
rectangular hull H. Retained analytic/AD interval derivatives on H give
diagonal Hessian lower bounds d0,d1 and absolute mixed bound c01. If d0,d1>0
and c01^2<d0*d1, take an outward upper rho for c01/sqrt(d0*d1). Then
mi=(1-rho)*di>0 gives a valid diagonal quadratic-form lower bound for the
Hessian throughout H. At zero mixed bound the diagonal is used directly.

For exact displacements t_i in the target box and bounded guide gradients gi,
Taylor's integral remainder gives

```
F(c+t) >= F(c) + sum_i (gi*t_i + mi*t_i^2/2).
```

Each one-dimensional quadratic is minimized on its displacement interval.
For t<=0 the lower linear envelope uses the upper gradient endpoint; for
t>=0 it uses the lower endpoint. Endpoints and any included vertex -g/m
are evaluated with exact fractions, then converted outward. The guide can
lie outside B because its hull H bounds the full interpolation segment.
The guide value and nonzero gradient are enclosed explicitly. A small
residual is never replaced by an assumption that the guide is an exact root.

Both retained derivative/value channels must admit an exclusion. Natural and
v2 bounds remain conservative fallbacks. All kernels share directed Decimal
arithmetic; this is not an independent interval library or a formal proof kernel.

## Cores, exterior and a stronger global lower bound

Each core is centered on its exposed guide. Its composition radius is at most
0.001 times that guide's fraction, and its w radius is at most 0.001. Each
radius is also clipped to half the nearest face distance in the parent's
unique convex, face-free guide leaf. Cores therefore stay inside those
previously admitted neighborhoods. Convexity is recalculated for both channels.

Every parent leaf is retained as an exact geometric root. The two leaves
containing the guides are each split into a 3-by-3 grid around its core. This
aligns core faces without relying on a uniform fine grid. Other parent leaves
remain whole roots. The parent's verified positive lower bound may be reused
when it exceeds the registered exterior threshold delta. Other exterior roots
are bounded afresh and subdivided as needed. Inherited and fresh claims are
reported separately. All roots must have complete dyadic partitions; shared
cell faces are allowed, overlapping interiors and holes are not.

Success requires F>=delta on the complete exterior, plus valid core lower
bounds and analytic tails. The strict sublevel F<delta is then confined to
the two cores. Core labels do not claim every point in a core is low energy.
Let L be the minimum of zero, the verified core/exterior lower bounds and
the tail lower bounds. Then F>=L everywhere. Let U be the retained feasible
candidate upper bound at constructed z=(xL_guide+xV_guide)/2. Its global
Gibbs gap is at most U-L. These are new derived model bounds on exposed inputs.

For any globally optimal finite configuration, its outside-core mole weight A
satisfies A*delta+(1-A)*L<=U, hence

```
A <= (U-L)/(delta-L).
```

This is an amount bound until the additional equilibrium argument below is
verified. An exterior point with both value upper bounds below delta refutes
the registered exterior claim only; it is not evidence of physical instability.

## Existence and reduction to a two-phase optimum

Compactness is checked rather than assumed. For every composition, choose
w=-ln(B(x)), where B=P*b/(RT). This lies in the compact w domain when its
interval bounds do. Since h<=0, C>=0 and the attraction logarithm is nonnegative,
the trial has F<=Bmax-min(mu). If each volume-tail lower bound strictly exceeds
this uniform trial upper bound, every state outside the compact w domain can
be replaced by a cheaper state at the same composition. Thus optimization
may be restricted to a compact rectangle where F is continuous.

For any three distinct phase compositions, a nonzero change in their weights
can preserve both total weight and mean composition. Choose its sign so the
linear change in energy is nonpositive, and move until one weight becomes
zero. If compositions coincide, keep the lowest-energy state at that composition.
Repeated elimination reduces any finite configuration to at most two states
without increasing energy. Two-state configurations on the compact rectangle,
with a closed fixed-z constraint, form a nonempty compact set. The minimum is
therefore attained and is also the minimum over arbitrarily many finite phases.

Let the composition core intervals be [l0,l1] and [v0,v1], with l1<z<v0.
For beta0=1/10, require

```
(U-L)/(delta-L) < beta0
z > beta0+(1-beta0)*l1
z < (1-beta0)*v0.
```

If one state in a two-state optimum had weight below beta0, the other would
have weight above 1-beta0 and must lie in a core. Even placing all of the
small state's composition at 1 or 0 cannot meet z by the last two inequalities.
Both weights are therefore at least beta0. The exterior amount bound then
puts both states inside cores. They must occupy opposite cores because z
lies strictly between the two composition intervals. A single-state optimum
is excluded by the same argument.

## Excluding any additional equilibrium state

At a two-state optimum, each contact value lies between L and
M=L+(U-L)/beta0. The line ell through those contacts is globally supporting:
any state below it could be mixed with the opposite contact to reproduce z
at lower energy. Its slope magnitude is at most (M-L)/(v0-l1), so for every
x in [0,1] a conservative upper bound is

```
ell(x) <= S = M+(M-L)/(v0-l1).
```

Require S<delta. Exterior states then lie strictly above the true supporting
line. Every positive-weight state in any optimum must contact that line and
therefore lies inside a core. A positive Hessian makes F-ell strictly convex
on each core, allowing at most one contact state there. There is exactly one
state in each core. The supporting slope is unique at the interior bulk z,
so the phase pair is unique up to relabeling or splitting identical copies.
The same pair is optimal over the guaranteed bulk interval [l1,v0].

This proves existence and uniqueness of enclosed model states; exact point
coordinates are not reported. Exterior separation includes core faces, so
contacts lie in the core interiors and satisfy the model stationarity conditions.
The argument is limited to the stated bulk/mole ensemble and model assumptions.

## Composition and fixed-processing proxy

The true model liquid composition lies in [l0,l1] and vapor composition in
[v0,v1]. At the constructed z, the vapor mole-weight interval is

```
[(z-l1)/(v1-l1), (z-l0)/(v0-l0)].
```

For a fixed numerator N*=K_parent*x_parent, define the proxy K=N*/x_liquid.
Its ratio to the exact serialized parent reference is enclosed by
[x_parent/l1,x_parent/l0]. At radius 0.001*x_parent this lies within
[1/1.001,1/0.999]. This is an inverse-composition proxy with every other
processing factor frozen. It is not an uncertainty interval for physical
Henry data, the original experimental reduction or an infinite-dilution limit.

All inequalities are checked with exact fractions or outward interval values.
The derivations, the PR variational model and shared arithmetic remain trusted
assumptions requiring review. Inputs and earlier outcomes are exposed and
immutable; there is no new observation, fit, independent physical holdout,
temperature-scale correction, reaction, hardware or operating authority.
