# Stationary composition interfaces with certified model widths

Version `en02/interface-profile/1.0.0`, 2026-11-22. The whole portfolio goal
remains active. This work characterizes an implicit stationary interface for
all four accepted dimensionless regular-solution potentials, with no new
material measurement or independent confirmation cohort.

The [derivation](../../../../successors/interface-profile-v1/reference.md)
defines the relative energy on the entire real line, with opposite binodal
limits a,h=1-a at infinity. For positive b, let epsilon=sqrt(b)/pi and
W(c)=f_w(c)-f_w(a). The unique increasing wall modulo translation satisfies

    X(c)/epsilon=integral_(1/2)^c du/sqrt(2W(u)),
    epsilon*c_x=sqrt(2W(c)),   epsilon^2*c_xx=f_w'(c).

The reflected wall gives the opposite orientation. AM-GM and the primitive
chain rule prove that every finite-relative-energy connection has energy at
least epsilon*J, with equality precisely for a translated wall of the stated
orientation. Thus the wall is an exact implicit global minimum in this
connection class. No numerical shooting optimizer or finite-domain field is
substituted for that proof. Unshifted bulk energy on the infinite line is not
the finite quantity being minimized.

Width is defined using explicit composition levels: c_q=a+q(h-a), with
q=1/16,1/8,1/4. The span to c_(1-q) equals epsilon*I_q. These are respectively
6.25–93.75%, 12.5–87.5% and 25–75% widths across the binodal composition gap.
They are not 10–90% widths. The table encloses width/epsilon outward to six
decimal places; the underlying rational certificates are more precise.

| Interaction w | Lower fraction q | Width/epsilon |
| --- | --- | --- |
| 201/100 | 1/16 | [27.011407, 27.011495] |
| 201/100 | 1/8 | [19.416717, 19.416740] |
| 201/100 | 1/4 | [10.966769, 10.966775] |
| 3 | 1/16 | [2.228426, 2.228432] |
| 3 | 1/8 | [1.654058, 1.654061] |
| 3 | 1/4 | [0.964361, 0.964362] |
| 4 | 1/16 | [1.404178, 1.404182] |
| 4 | 1/8 | [1.065398, 1.065400] |
| 4 | 1/4 | [0.632745, 0.632746] |
| 6 | 1/16 | [0.882057, 0.882059] |
| 6 | 1/8 | [0.684573, 0.684575] |
| 6 | 1/4 | [0.413896, 0.413897] |

All twelve intervals satisfy the registered relative-width target 1e-4;
the largest relative enclosure width is below 3.22e-6. This is a numerical
enclosure, not measurement uncertainty. Every potential has seven implicit
level positions, including the exact center c=1/2 at X=0: 28 points in total.
Wider composition spans are strictly wider in every card.

The full 0–100% pure-phase width is infinite. Positive bulk-well curvature
k=f_w''(a) gives exponential tails of model length epsilon/sqrt(k).
The maximum gradient is sqrt(2W(1/2))/epsilon. Therefore energy and stated
quantile widths both scale with sqrt(b), while maximum gradient scales with
its reciprocal. The energy-width product divided by epsilon^2 equals J*I_q,
independent of b. No time scale, mobility or kinetic rate is inferred.

These facts do not identify a finite Neumann optimizer. A nontrivial wall
cannot reach a pure phase at a finite coordinate; a finite truncation has
nonzero endpoint slopes. Finite constrained minimizers can have different
turning compositions and chemical potential. Their global phase map, including
the older unresolved off-half and below-reflection-gate cases, remains open.
No new global energy comparison among those finite fields is claimed.

All 147 source views and 1,470 old state labels remain. Sixty interior
coexistence means reference their interaction's three width cards, yielding
180 references; these are same-potential joins, not 180 independent interfaces
or transfers to finite inventory. The 87 accepted uniform-global views and
all 180 prior finite-stiffness energy brackets retain their original outcomes.

The primary uses the four complete old g=sqrt(2W) tapes in place. Since g is
positive and concave on the half profile, its reciprocal is convex: midpoint
rectangles give lower integral bounds and trapezoids give upper bounds on
each cell. The dyadic quantiles coincide exactly with old cell boundaries.
Outward 112-bit reciprocal rounding bounds denominator growth during sums.
The separate audit recomputes all 8,196 nodes with inherited independent
192-bit integer logarithms/root arithmetic and checks all 8,704 new reciprocal
cells at 160-bit inverse precision. It independently contains 145 reported
intervals. Source intervals, Fraction, written wall theory and quadrature rule
are shared; there is no formal proof assistant or independent physical review.

The first capture/audit and both complete Python 3.11.16/3.12.14 study/audit
replays match canonical bytes. The 35 controls per runtime include an exact
logistic-wall quadrature benchmark and actual source metadata admission.
Twenty-two whole-record refusals reuse a complete secondary reconstruction;
eight derived FND artifacts pass 24 generic tamper checks and three source-graph
refusals. Four complete CSV tables retain 191 rows and 1,799 cells. Four native
checks preserve 25 tests per runtime, eight pilot/816 main attempts, all 816
independent Decimal ledgers and 31 FND records. No old scientific source,
protocol, failure or first outcome is rewritten.

All quantities remain dimensionless authored model results. No calibrated
gradient coefficient, nanometres, physical surface energy, material ranking,
temperature, nucleation barrier, voltage, Wh/kg, battery gain, native admission
or operating authority follows. The primary reference is model context, with
no numerical material width or coefficient imported. Physical transfer requires
supported energy/length scales, geometry and appropriate boundary conditions.

Storage Guard fails without a reserve exception. New evidence stays within
the prospective 16 MiB cap; no environment, dependency, worktree, database,
source-tree copy, installation, hardware, publication or recovered-laptop merge
was introduced. Source export and fresh installation remain pending.

Canonical [study](../../../../successors/interface-profile-v1/results/study.json),
[audit](../../../../successors/interface-profile-v1/results/audit.json),
[analysis](interface-profile-analysis.json), [owner receipt](interface-profile-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-22/interface-profile-verification.json).
