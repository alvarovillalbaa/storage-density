# Bounds on global energy beyond stationary existence

The new all-field bounds quantify how far the19 existing mean-half
fundamental profiles could lie above the global minimum of the authored closed
regular-solution functional. All19 analytic refinements strengthen the first
block bounds. Eight profiles have excess-energy upper bounds below0.000001;
the largest is at most0.024210245849 in this dimensionless normalization.
All19 exact global-minimum statuses remain NOT_DETERMINED.

## Complete results and units

All42 parent amplitude cards remain:19 eligible fundamentals and23 refusals
of the symmetric stationary family. Three block/bin resolutions give57
coercive lower relaxations. They include9,773,600 reachable Bellman states and532
state-table hashes. The positive-moment refinement adds57 convex-polynomial
certificates,55 with interior minima and two at the variance-domain endpoint.
No parent coefficient,profile or energy enclosure is refitted.

The table uses outward rounding to12 decimal places. Its global bracket uses
the best lower bound and the smaller of uniform energy0 and the parent profile
upper energy. The profile excess-energy bound instead retains the original
profile upper energy,even if that upper endpoint is positive. These are
mathematical bounds in the stated model,not Wh,Wh/kg,confidence intervals or
physical measurement uncertainty.

| w | Amplitude | Lower bound from blocks | Refined global-minimum bracket | Profile excess-energy upper bound |
| --- | --- | --- | --- | --- |
| 201/100 | 1/256 | -0.000016413862 | [-0.000000000175, -0.000000000042] | 0.000000000133 |
| 201/100 | 1/64 | -0.000016413862 | [-0.000000044941, -0.000000028839] | 0.000000016102 |
| 3 | 1/256 | -0.023076824877 | [-0.000000000175, 0.000000000000] | 0.000000007509 |
| 3 | 1/64 | -0.023088609637 | [-0.000000044751, 0.000000000000] | 0.000000134098 |
| 3 | 1/16 | -0.023284466137 | [-0.000011582181, -0.000005819240] | 0.000005762940 |
| 3 | 1/4 | -0.027529423500 | [-0.003615381200, -0.002371036119] | 0.001244345081 |
| 3 | 3/8 | -0.039861884373 | [-0.027129576829, -0.017983751906] | 0.009145824922 |
| 4 | 1/256 | -0.058866646563 | [-0.000000000175, 0.000000000000] | 0.000000014960 |
| 4 | 1/64 | -0.058887677595 | [-0.000000044750, 0.000000000000] | 0.000000253307 |
| 4 | 1/16 | -0.059226875283 | [-0.000011578311, -0.000003908454] | 0.000007669856 |
| 4 | 1/4 | -0.065973860558 | [-0.003584640231, -0.002313700929] | 0.001270939301 |
| 4 | 3/8 | -0.080754379786 | [-0.025709072656, -0.016712131490] | 0.008996941165 |
| 4 | 7/16 | -0.101932688822 | [-0.068958816875, -0.044748571026] | 0.024210245849 |
| 6 | 1/256 | -0.144222320198 | [-0.000000000175, 0.000000000000] | 0.000000029861 |
| 6 | 1/64 | -0.144252960067 | [-0.000000044750, 0.000000000000] | 0.000000491726 |
| 6 | 1/16 | -0.144747092238 | [-0.000011576387, -0.000000092049] | 0.000011484338 |
| 6 | 1/4 | -0.153844290075 | [-0.003571066352, -0.002240842235] | 0.001330224116 |
| 6 | 3/8 | -0.172351043479 | [-0.025272950118, -0.016208781645] | 0.009064168472 |
| 6 | 7/16 | -0.194299798081 | [-0.065437504652, -0.041718692204] | 0.023718812447 |

The six parent numerical energy-sign indeterminacies remain unchanged.
A polynomial's minimizing variance need not be realizable by a profile that
attains every inequality;its upper polynomial value is not a physical energy
upper bound. A small nonzero excess-energy bound does not establish exact
global minimality. These results identify no full phase diagram or kinetics.

## Continuous relaxation and additive refinement

The [v1 derivation](../../../../successors/global-energy-v1/reference.md)
starts with every H1 field in[0,1] at mean1/2. Semiconvexity and block
Poincare bound unresolved within-block variation;tent weights bound neighboring
mean differences. Closed composition bins and a relaxed inventory resource
produce an integer lower-energy path problem. An integer parabola envelope
evaluates its Bellman recursion. A separate Monge divide-and-conquer calculation
reconstructs every reachable state and all integer coefficients.

The first57 lower bounds are valid but sometimes broad. The separately
[frozen1.0.1 refinement](../../../../successors/global-energy-v1/analytic-refinement-v1.0.1/README.md)
was registered after those outcomes were inspected. It retains all first
code and outcomes. Positive entropy coefficients,Poincare and Jensen reduce
the energy to a convex polynomial in variance. Degrees2,8,32 supply certified
lower supports;direct derivative/bracket checks use no primary root-finder.
No new empirical confirmation or novelty-priority claim follows.

The mathematical references are the inspected primary
[Poincare-Wirtinger paper](https://arxiv.org/pdf/1207.0680),Introduction Eq1.2,
and [Felzenszwalb-Huttenlocher](https://cs.brown.edu/people/pfelzens/papers/dt-final.pdf),
Section2.1,for min-convolution context. Both routes share the written
variational inequalities,rational arithmetic and accepted parent enclosures.
They are not a formal proof checker or independent physical evidence.

## Checks and preserved boundaries

Twenty-four block controls and six refinement controls pass per runtime.
Both versions pass four exact study/audit replays on Python3.11/3.12,eight
phase replays in total. Twelve whole-report corruptions spanning both versions
are refused. Eight dimensionless FND artifacts and24 structured
producer/payload/unit refusals pass. Both native25-test suites pass.
Original824-attempt/816-row main proof is reused through unchanged bound files,
not rerun or relabelled as new evidence.

Earlier failed transfer/voltage models,source measurements,indeterminate
findings and native pack results remain unchanged. Source export/fresh
installation remain unexecuted under Storage Guard. No new measurements,
source downloads,environments,Git publication or recovered-laptop merge.

- [Combined analysis](global-energy-analysis.json),[19 profiles](global-energy-profiles.csv),
  [57 block rows](global-energy-blocks.csv),[2128 node costs](global-energy-node-costs.csv),
  [532 levels](global-energy-levels.csv),[57 moment certificates](global-energy-moments.csv)
  and [23 source-family refusals](global-energy-source-refusals.csv).
- [Block first report](../../../../successors/global-energy-v1/results/study.json)
  and [independent audit](../../../../successors/global-energy-v1/results/audit.json).
- [Refinement first report](../../../../successors/global-energy-v1/analytic-refinement-v1.0.1/results/study.json)
  and [direct certificate audit](../../../../successors/global-energy-v1/analytic-refinement-v1.0.1/results/audit.json).
- [Owner verification](global-energy-verification.json) and
  [portfolio checkpoint](../../../../../docs/results/2026/11-19/global-energy-verification.json).

Exact fundamental global minima,off-half-mean phase maps,dynamical stability,
material/geometry/surface/elastic calibration and thermal/current response
remain open. No electrode OCV,usable pack energy,aircraft coupling,physical
qualification or operating authority is inferred.

