# Local minimality at the marginal gradient stiffness

The [protocol](../../../../successors/marginal-quartic-v1/protocol.json) and
[full-complement derivation](../../../../successors/marginal-quartic-v1/reference.md)
resolve a nonlinear question left open by a zero first Hessian. At each mean's
positive first-mode marginal stiffness, the reduced quartic coefficient is
Q4=f4/64-f3^2/(192*b0). A positive coefficient proves strict local uniform
minimality in the fixed-mean H1 topology. A negative coefficient supplies
arbitrarily small admissible fields with lower energy. A zero coefficient
requires higher-order analysis and remains unresolved.

All **147 inherited interaction/mean views** remain:

| Marginal disposition | Views |
| --- | ---: |
| No positive marginal stiffness | 103 |
| Strict local uniform minimum at positive marginal stiffness | 40 |
| Uniform is not a local minimum at positive marginal stiffness | 4 |
| Zero-quartic nonlinear unresolved on this finite grid | 0 |

The four negative cases are w=4 at means 3/20 and 17/20, and w=6 at means
1/10 and 9/10. Thus absence of a linearly growing mode at marginality does
not itself establish local minimality. The positive result controls the full
infinite complement; it does not restrict admissible perturbations to two modes.

For each of the four inherited interactions above two, the zero-quartic locus
is enclosed continuously in composition. With q=m*(1-m), its smaller root
solves 36*w*q^2-(12*w+22)*q+7=0. Reflection supplies the upper-composition root.
All printed root endpoints below round outward:

| w | Lower positive-b0 boundary, lower | Boundary, upper | Lower zero-quartic mean, lower | Zero-quartic mean, upper |
| --- | ---: | ---: | ---: | ---: |
| 201/100 | 0.464732719207 | 0.464732719208 | 0.472606065037 | 0.472606065038 |
| 3 | 0.211324865405 | 0.211324865406 | 0.241450906279 | 0.241450906280 |
| 4 | 0.146446609406 | 0.146446609407 | 0.169481469435 | 0.169481469436 |
| 6 | 0.091751709536 | 0.091751709537 | 0.106765798951 | 0.106765798952 |

The open interval between each exact lower boundary and its zero-quartic root,
and its reflected interval, have Q4<0: **eight continuous negative bands**.
The central open intervals give **four positive bands**. Each mean uses its own
b0; these are not composition regions at one fixed stiffness. The eight actual
zero-quartic boundary points remain nonlinear-unresolved, despite no finite-grid
case falling exactly there. They are not labelled tricritical points.

## One finite witness

At w=4, m=3/20, b0=8/51, the quartic coefficient is -20795000/397953.
The smooth field

    c(s)=3/20+(3/160)*cos(pi*s)+(35/4352)*cos(2*pi*s)

keeps its mean exactly, remains strictly between zero and one, and satisfies
both no-flux boundaries. Its dimensionless excess energy lies inside
[-0.000008569753,-0.000002575783]. The separate sixth-order Taylor enclosure
lies inside the primary fourth-order enclosure with rigorous remainders.
The same field proves a strict-local/non-global uniform interval
**8/51 < b < 0.165304125500**; its printed upper endpoint is rounded inward.
The w=6 lower-mean witness similarly gives
**8/9 < b < 0.890215189406**, with outward excess-energy bounds
[-0.000001071527,-0.000000109169]. Reflected means retain identical energies.

These constructive bands are narrower than the prior ramp-catalog bands.
No old critical lower bound improves. The new result is the local classification
at marginality and its continuous composition sign regions. All **1,470 original
state labels** remain: 1,072 unique global uniform minima, 288 unstable uniform
exclusions, 18 strict-local/non-global cases and 92 unresolved global cases.
All earlier 56 unresolved all-field critical intervals remain unresolved.
The study's global-status field concerns the quartic reduction only; it does
not withdraw any global proof retained in its parent view or original states.

The [147-view table](marginal-quartic-views.csv),
[seven-interaction locus table](marginal-quartic-loci.csv) and
[1,470-state table](marginal-quartic-source-states.csv) retain exact rational
values and every disposition. The [first study](../../../../successors/marginal-quartic-v1/results/study.json)
and [separate audit](../../../../successors/marginal-quartic-v1/results/audit.json)
check 44 full-complement normal forms, four finite negative-energy fields and
all seven interaction loci. Both implementations share written theory and
source parameters; this is not a formal proof checker.

Thirty source-free controls pass per interpreter, followed by four exact new
phase replays and four parent phase replays. Twelve complete report forgeries
and 15 FND tamper cases are rejected. Five derived artifact envelopes claim no
new dataset. Analysis tables reproduce exactly on both runtimes. Native checks
retain 25 unit controls per runtime, 8 pilot/816 main replay, independent energy
accounting of all 816 main rows and 31 FND envelopes. The
[owner receipt](marginal-quartic-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-20/marginal-quartic-verification.json)
bind current checks and preservation of earlier evidence and other repositories.

This is dimensionless variational analysis of the written closed functional.
No physical size, mobility, temperature, attraction rate, nucleation barrier,
escape time, hysteresis, OCV, battery performance or chemistry ranking follows.
Global nonuniform minimizers, zero-quartic higher-order behavior and physical
validation remain open. Source export/fresh installation remain storage-gated.
No hardware, publication, operating authority or recovered-laptop merge occurred.
Next: higher-order behavior on the zero-quartic locus, or global energy bounds,
with dimensional/material identification kept as a separate evidence gate.
