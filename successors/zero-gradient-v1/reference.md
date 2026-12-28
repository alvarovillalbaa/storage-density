# Function space matters when the gradient penalty vanishes

The inherited [bulk hull](../regular-solution-v1/reference.md) and
[finite-gradient functional](../finite-gradient-v1/reference.md) fix the model.
[Burch and Bazant (2009), equations 1 and 5](https://arxiv.org/html/0906.3869v1)
provide the regular-solution gradient-functional context. Their surface-reaction
model is richer; this successor uses only the written closed, fixed-mean energy.
The source was read on 2026-11-20. No material coefficient, size, measured result
or physical claim from that paper enters this calculation.

On [0,1], let E_b[c]=∫[f_w(c)+b c_s²/(2π²)]ds, with fixed mean m∈(0,1),
0≤c≤1, and f_w(c)=c ln c+(1−c)ln(1−c)+w c(1−c), continuously extended at
the pure endpoints. The energy is dimensionless. The b=0 variational problem
is posed over H1([0,1]), whose fields have continuous representatives, and
separately over bounded measurable fields. We do not use a singular b→0 limit
of the earlier local reduction, which divides by b.

## Complete zero-gradient attainment classification

For w≤2, f is strictly convex (its isolated zero curvature at w=2,c=1/2 does
not create a linear interval). Strict Jensen gives the unique uniform global
minimum for every fixed m in either space.

For w>2 let a and h=1−a be the equal global minima of f. Their accepted
common tangent is horizontal; the convex hull equals f outside [a,h] and f(a)
inside. The convex hull and Jensen give E_0[c]≥f_hull(m) in either space.
For m<a or m>h, the tangent at m touches f only at m, so equality forces uniform.
At m=a or h, equality requires values in {a,h}; the endpoint mean again forces
uniform almost everywhere. Thus these means have unique uniform global minima.

For a<m<h, the measurable mixture taking a on fraction
α=(h−m)/(h−a) and h on fraction 1−α attains f(a). An H1 field with energy f(a)
would take values only in {a,h} almost everywhere, because f>f(a) elsewhere.
Continuity on the connected interval then forces it to be constant, contradicting
the interior mean. Hence no H1 field attains the infimum. The recovery sequence
below proves the lower bound is sharp within H1. An ideal mixture and a finite
interface therefore have different attainment status in this model.

## Local classification at zero stiffness

For an interior uniform composition, f''(m)>0 gives a strict H1-local minimum:
small H1 perturbations are uniformly small in one dimension; Taylor expansion
then bounds the energy below by a positive multiple of ∫(c−m)². This does not
give quadratic H1 coercivity, because there is no derivative penalty at b=0.
If f''(m)<0, a sufficiently small mean-zero cosine decreases energy.

At off-center f''(m)=0, f'''(m)=(2m−1)/[m²(1−m)²] is nonzero. Set
u=ε[cos(πs)+σ cos(2πs)], σ=−sign(f'''). This smooth field has mean zero,
zero first and third endpoint derivatives, and ∫[cos(πs)+σ cos(2πs)]³=3σ/4.
Thus ΔE=σ f''' ε³/8+O(ε⁴)<0 for sufficiently small ε>0. Uniform is not a
local minimum at either off-center zero-curvature boundary.

The singular endpoint w=2,m=1/2 is different. For |u|≤1/2 the positive entropy
series gives

```text
f_2(1/2+u)−f_2(1/2) = Σ_(k≥2) (2u)^(2k)/[2k(2k−1)] ≥ (4/3)u^4.
```

Integration proves a unique global uniform minimum despite a zero Hessian in
every zero-stiffness mode. This endpoint does not inherit the positive-b
complement estimate or its singular sixth-order coefficient. Three registered
cosine amplitudes provide separate finite-series arithmetic illustrations.

## Inventory-preserving C2 recovery family

For a<m<h put d=h−a and use S(t)=10t³−15t⁴+6t⁵ on [0,1]. Its identities are
S(1−t)=1−S(t), ∫S=1/2, S'=30t²(1−t)²≥0 and ∫(S')²=10/7. Both first and
second derivatives vanish at the ramp endpoints. Join a low plateau of length
α−τ/2, a ramp a+d S over width τ, and a high plateau of length 1−α−τ/2.
For 0<τ≤2min(α,1−α) both plateau lengths are nonnegative. Exact inventory is
a(α−τ/2)+h(1−α−τ/2)+τ/2=m. The field is H1 and C2, flat near the domain
boundaries for the strictly smaller registered widths. It is a trial field,
without a stationary Euler-Lagrange or dynamic-trajectory claim.

On [a,h], 0≤f−f(a)≤B=f(1/2)−f(a). Consequently

```text
0 ≤ E_b[c_tau]−f(a) ≤ B*tau + 5*b*d^2/(7*pi^2*tau).
```

At b=0 these positive-width fields converge in energy to the unattained H1
infimum; their derivative norms diverge as τ decreases. At b=τ², π>3 gives
the outward upper bound τ(B+5d²/63). More generally choose τ=√b once it fits
the fixed mean's inventory cap. The hull lower bound and this recovery family
prove inf E_b→f(a) as b↓0, with an O(√b) upper rate for each fixed interior
mean. The constant is a conservative bound, not an optimal surface tension.

The primary uses inherited binodal/minimum/lever boxes to make a positive lower
inventory cap and outward upper coefficient. It retains all registered widths
cap_lower/2^k, k=2,4,6, and their b=τ² values. The reported energy quantities
are upper bounds on trial excess above the true bulk infimum; they are not
numerically evaluated minimizing energies or two-sided physical uncertainty.

The auditor independently solves four binodals in Decimal80, recomputes all
147 hull energies/classifications, verifies exact polynomial/inventory identities
and all recovery bounds, and uses a separate positive-series recurrence at the
critical endpoint. Both use the same accepted model and source intervals. These
checks do not constitute a formal proof checker or new empirical evidence.
The finite positive-b global phase map, interface metrology, kinetics, barriers,
hysteresis, OCV and pack performance remain open. All prior state labels and
outcomes remain unchanged in their owning versions.
