# A sharp interface coefficient and finite-stiffness energy bounds

The [frozen successor](../../../../successors/surface-energy-v1/README.md)
sharpens the earlier O(sqrt(b)) recovery ceiling in the same dimensionless
regular-solution energy. For each fixed mean strictly inside coexistence,

    lim_(b down to0) (min E_b-f(a))/sqrt(b)=J(w)/pi,
    J(w)=integral_a^(1-a) sqrt(2*(f(c)-f(a)))dc.

The [reference](../../../../successors/surface-energy-v1/reference.md) gives
the all-field lower and inventory-preserving upper arguments. This is a
one-interface result for free boundary compositions on[0,1], not a periodic
or fixed-endpoint extension. The mean is fixed; convergence is not asserted
uniformly as it approaches a binodal. Positive-b minimizers exist by the
direct method, but no stationary optimizer is computed.

All **147 parameter views and 1,470 old labels** remain. Sixty interior
coexistence means share four interaction-specific coefficients; the other
87 views retain the accepted unique uniform global minimum for every b>=0.
Outward nine-digit coefficient enclosures are:

| Dimensionless interaction w | J(w)/pi lower | J(w)/pi upper |
| --- | ---: | ---: |
| 2.01 | 0.000158063 | 0.000158064 |
| 3 | 0.091759757 | 0.091759800 |
| 4 | 0.177790941 | 0.177791053 |
| 6 | 0.301354450 | 0.301354818 |

These four integral intervals all meet the frozen relative-width target1e-5.
Concavity of sqrt(2W) on the lower half of the interface makes composite
trapezoids lower bounds and midpoint rectangles upper bounds. All **8,196
integrand nodes and 4,096 quadrature cells** are checked, including the exact
binodal zeros; sampled values alone are not treated as integral upper bounds.
The complete node tapes total865,229canonical/220,692gzip bytes, with separate
canonical and container hashes. Truncated integrals reuse aligned full cells.

For each of the60interior means, N=8,32,128 sets
epsilon=(cap_lower/N²)² and b=pi²*epsilon². The exact symbolic b definition is
retained with an outward interval. A regularized implicit transition has width
below cap_lower/N²; symmetry and positive outer plateaus preserve inventory
exactly. Internal derivative jumps are H1-admissible. This is a trial field,
not a stationary or dynamic solution.

Every H1 field either crosses both truncated well neighborhoods or avoids one.
AM-GM bounds the crossing cost; a global quadratic well-distance bound and
an affine support inequality bound the avoidance cost. Taking their minimum
gives a universal finite-b energy lower. The regularized transition gives a
constructive upper. All **180 finite-stiffness brackets have positive lowers**;
all use the crossing branch at these registered inputs. No field catalogue
is substituted for the all-field argument.

All **180 new upper ceilings strictly improve** the old quintic recovery
ceiling at the same new b. At N=128, the conservative ceiling reductions range
from47.1586433% to86.7610392%; at N=8 they range from15.2543305% to73.9431322%.
These are changes in energy bounds, not computed changes in optimizing
profiles or physical battery/interface performance. The old1,470state labels,
56unresolved all-field stiffness intervals,local/non-global bands and all
earlier frozen outcomes are unchanged; the complete positive-b phase map
remains open.

The primary reuses pinned directed Decimal interval arithmetic and a Machin
pi bound. The separate auditor uses192bit integer-rounded96term atanh
logarithms, integer square roots, a64term alternating pi series, independent
root-sign/minimum Taylor checks and monotone free-energy endpoint ranges.
It contains every carried node, reconstructs every quadrature sum and verifies
all finite lower/upper, width, plateau, inventory and same-b old-ceiling
certificates. Proposed radical uppers are checked by exact squaring.
The implementations share accepted intervals, IO and the written theory;
they are not a formal proof checker or independent empirical validation.

The [analysis](surface-energy-analysis.json) and four CSV tables retain all
8,527 rows and45,616cells. The [owner receipt](surface-energy-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-21/surface-energy-verification.json)
record24controls per runtime, exact study/audit replays on Python3.11/3.12,
14whole-report refusals, four integrand refusals and six scalar finite-certificate
refusals. Six derived FND envelopes retain18generic and three transitive graph
refusals. FND verifies structure and bytes, not physical truth. Four native
commands preserve25tests per runtime,824pilot/main attempts,816independent
Decimal main-row balances and31native FND records. Root tests,24repository
diff checks, all previous bindings, frozen metadata and other repository
identities/statuses are checked separately.

The theoretical [Burch and Bazant source](https://arxiv.org/html/0906.3869v1)
was reopened for equations1and5; no new empirical data or coefficient enters.
All old binodal/minimum boxes and classifications are accepted source evidence,
not globally rerun proofs. The original failed zero-gradient audit and its
exact-symmetry correction remain intact. All prior results were exposed before
freeze; there is no protected holdout or external preregistration.

Start Storage Guard:10.6GiB free versus34.0GiB required. Existing stdlib
interpreters were reused read-only; no environment, dependency, worktree copy
or large build was created. Fresh gitless export/installation remain
storage-gated. No calibrated gradient coefficient,physical interface energy
or width,temperature/length mapping,kinetics,nucleation barrier,hysteresis,
voltage,Wh/kg,pack improvement or native consumer applicability is established.
No hardware,operating authority,publication or recovered-laptop merge occurred.
Next:finite-b optimizing profiles/phase boundaries or independently supported
material coefficients and interface metrology,each in a separately registered
successor. The whole research-portfolio goal remains active.
