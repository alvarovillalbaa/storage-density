# Finite Neumann interfaces versus the infinite-line wall

Keep the same closed dimensionless regular-solution functional as the parent:

    E[c] = integral_0^1 [f_w(c)+epsilon^2*c_s^2/2] ds,
    f_w(c)=c ln c+(1-c)ln(1-c)+w c(1-c), epsilon=sqrt(b)/pi.

Here w>2,b>0,c is H1 with values in[0,1] and mean1/2. Boundary compositions
are free; stationary solutions have natural Neumann derivatives and constant
chemical potential. Define binodals a<h=1-a, W(c)=f_w(c)-f_w(a), and
c_q=a+q(h-a), with q=1/16,1/8,1/4. The parent infinite-line wall has
epsilon*c_s=sqrt(2W) and pure phase limits only at infinite coordinate.

## Finite first integral and a complete controlled family

Choose 0<rho<1 and eta=rho W(c_q). W increases strictly from0 at a to its
barrier at1/2. Thus a unique l in(a,c_q) satisfies W(l)=eta. Its reflected
upper endpoint is1-l. The symmetric increasing zero-mu stationary orbit obeys

    epsilon*c_s = sqrt(2(W(c)-eta)), l<=c<=1-l.

Endpoint derivatives vanish. The finite travel integral is integrable at both
endpoints because W'(l)>0. Choose epsilon as the reciprocal of that full
travel integral to make the physical source-coordinate interval have length1.
Equivalently, delta=1/2-l and the exact inherited period formula gives
b=2/J(delta)^2. The parent monotonic period theorem guarantees one such positive
b, and the reflected profile has the same mean. No new numerical period,
stiffness, unit-domain width or optimizer energy is asserted here.

For rho=0, l=a and the endpoint integral diverges logarithmically. That case
is the infinite-line limit with b tending to0; it is not a finite positive-b
Neumann orbit. We retain it separately as an exact old-width control.

## A quantitative interface approximation

For every positive-depth finite orbit, the distance between the same fixed
bulk-binodal quantiles, divided by its intrinsic epsilon, is

    I_eta = integral_(c_q)^(1-c_q) [2(W(c)-eta)]^(-1/2) dc.

The infinite-line value is I_0. Since W(c)>=W(c_q) throughout this interval,

    I_0 < I_eta <= I_0/sqrt(1-rho), for 0<rho<1.

Strictness on the left follows pointwise. Differentiation on the compact
positive-denominator interval also proves I_eta increases strictly in eta.
Dominated convergence, or the displayed bound, shows I_eta/I_0 tends to1 as
rho tends to0. Thus rho<=1-(1+r)^(-2) is a sufficient universal condition for
relative width excess at most r. It is not claimed necessary or sharp for
each potential. The study encloses actual ratios at four nonzero rho values.

The comparison uses a common intrinsic epsilon scale. At finite depth the
exact unit-domain epsilon is constrained by the period; there is no finite
positive-b infinite-line profile on the same unit interval. Multiplying the
normalized widths by an independently calibrated physical gradient length
would require separate evidence. No nanometres or material ranking follow.

## Rigorous quadrature from the existing source nodes

Put g_eta(c)=sqrt(2(W(c)-eta)) on[l,1/2]. The sign of its second derivative
is the sign of G_eta=2(W-eta)W''-(W')^2. For c in(l,1/2),

    G_eta'(c)=2(W(c)-eta) f_w'''(c)<0,
    G_eta(l)=-(W'(l))^2<0.

Here f_w'''(c)=-1/c^2+1/(1-c)^2<0. Hence g_eta is strictly concave on that
half orbit. Its positive reciprocal is convex on[c_q,1/2]. At eta=0 the
parent concavity argument applies. Midpoint rectangles bound each reciprocal
integral below; endpoint trapezoids bound it above. Symmetry doubles the half.
No finite sampled maximum substitutes for this whole-cell argument.

The retained source tape uses c=a+(h-a)t/2 with 2049 endpoint/midpoint nodes.
Its point intervals are deliberately conservative; they cannot locate a finite
turning point to1e-12 composition by themselves. We refine the four inherited
binodal brackets to2^-96 using directed chemical-potential signs, then use a
midpoint Taylor enclosure of the minimum rounded outward128bits, contained
inside the original minimum interval. No old root, minimum or node is replaced.
The quantile potential W(c_q) is evaluated from monotone endpoint free energies
on that refined root bracket. This refines the derived depth parameter without
altering the exact family or source model.

The exact quantile start is t=2q, aligned at source node index4qN, N=1024.
For every source interval g_j in[L,H], eta in[e0,e1], the finite denominator
lies in[sqrt(L^2-2e1),sqrt(H^2-2e0)]. Strict positivity is checked before any
inverse. All cells are retained. The primary uses112bit integer square roots
and reciprocal bounds and80bit outward final sums. Endpoint brackets use
the old directed64digit Decimal logarithms and unchanged bulk minimum boxes.
The zero-depth calculation exactly reproduces the12old wall intervals.

The auditor checks the four proposed refined brackets with independent signs
and Taylor minima. It reconstructs all8196source nodes, now using those contained
refined root-coordinate intervals, with the pinned192bit integer logarithm and
minimum-Taylor code, then independently sums
160bit reciprocal bounds over43520cells. It checks the48endpoint brackets
using strict independent residual signs and monotonicity, without redoing
the primary bisection search. Source intervals, Fraction, records and written
algebra are shared. This is neither a formal proof assistant nor independent
human/physical validation.

## Old finite branches and limits of transfer

Every one of the42old stationary amplitude cards receives all three quantile
roles. The23no-orbit cards stay no-orbit. For each accepted orbit, compare its
lower turning composition with the complete source interval for c_q. If that
turn lies above c_q, those fixed bulk quantiles are never crossed; assigning
the infinite-wall width would be invalid. Strict crossings receive a certified
eta/W(c_q) interval and the universal ratio ceiling. Overlapping membership
intervals would remain unresolved. Old b values and all126replication slots
remain source data, not refitted coefficients or new confirmation.

The parent's reflection theorem gives global minima only in its stated band.
None of the new implicit finite profiles is promoted to global minimality
without applying that separate theorem at its own b. The old147views,
1470labels,15below-gate grid cases,56off-half critical intervals and six
indeterminate numerical energy signs stay unchanged. A complete finite-domain
phase map, kinetic stability and physical battery benefit remain open.

[Burch and Bazant (2009), equations1,2,5–7](https://arxiv.org/html/0906.3869v1)
were reopened on2026-11-22 for the regular-solution gradient and closed-boundary
context. Their surface reactions and material parameters are not imported.
The finite-width inequality and calculations above are explicit local
derivations, without novelty, material calibration or experimental claims.
