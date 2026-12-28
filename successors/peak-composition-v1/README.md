# Upper coexistence bounds from composition limits

The [regular-solution gradient energy](../finite-gradient-v1/reference.md)
on the unit interval has fixed mean composition m and stiffness b.
Spatial endpoints are free in the proof. The
[periodic equivalence](../periodic-gradient-v1/README.md)
transfers each critical stiffness by dividing by four. By reflecting
composition, the calculation uses m below 1/2.

## A bound on the peak of an energy competitor

Write l and M for the minimum and maximum of a nonconstant admissible
profile c, V for the integrated squared deviation from m and J for the
integrated squared derivative. The average of (c−l)(M−c) is nonnegative,
so V ≤ (m−l)(M−m). Integrating the derivative of (c−l)^(3/2) along
a path from a minimum to a maximum, then using Cauchy–Schwarz, gives

[
J geq rac{4(M-l)^3}{9(m-l)}.
]

Both use the same actual minimum l. If M ≥ 3m/2, the factor
(M−l)^3/(m−l)^2 is nondecreasing in l on [0,m). Its logarithmic
derivative has the sign of 2M−3m+l. Taking l=0 therefore gives

[
J/V geq rac{4M^3}{9m^2(M-m)}.
]

The right side is nondecreasing for M ≥ 3m/2. If a valid entropy
coefficient k gives bulk excess at least −(2w−k)V/2, then an energy
competitor at b>0 must satisfy b J/V ≤ π²(2w−k). A strict
violation of this necessary inequality at a rational p ≥ 3m/2
excludes all M≥p. The same proof applies to H1 profiles through
their continuous representatives and the chain rule.

## Updating the entropy coefficient

Let D(x) denote the binary entropy tangent residual about m. Start
with the [inherited support coefficient](../off-half-support-v1/reference.md)
at x=1−m, which applies on the whole composition interval. After
certifying a new p<1−m, use k(p)=2 D(p)/(p−m)^2. This applies to every
attaining composition of the supposed competitor. To see the required
monotonicity, set A(x)=(x−m)D'(x)−2D(x), the sign numerator of the
derivative of D(x)/(x−m)^2. A(m)=A'(m)=A(1−m)=0 and
A''(x)=(x−m)D'''(x). The last identity makes A strictly concave from
m to 1/2, then strictly convex from 1/2 to 1−m. It is negative on
the open interval from m to 1−m. On the other side of m, the integrated
curvature gives the existing coefficient 1/[m(1−m)], which is at
least k(p). The inherited spectral certificate uses that stronger
coefficient on the lower side and k(p) on both sides.

The algorithm iterates these implications for each trial stiffness. It
searches for the smallest admissible rational peak cutoff on the frozen
lattice. It stops with a proof if Poincaré or the inherited positive
quadratic form rules out the remaining nonconstant competitors. Each
terminal test uses directed entropy bounds. An unsuccessful trial
establishes no lower bound. The stiffness search retains only its final
positive certificate and leaves the inherited lower stiffness bound in
place. All source grid roles are retained for both boundary conditions.

The auditor independently encloses logarithms and pi, checks the
strict cutoff inequalities and terminal energy proofs, and reconstructs
every grid verdict from the verified parent. This numerical check relies
on the written continuum inequalities. The model describes static
dimensionless energy at fixed inventory. Material constants, kinetics,
power and device performance require separate evidence.
