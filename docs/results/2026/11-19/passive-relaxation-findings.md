# LFP finite-rest shape consistency and asymptotic limits

The new [protocol](../../../../successors/passive-relaxation-v1/protocol.json)
and [derivation](../../../../successors/passive-relaxation-v1/reference.md)
compute an exact source-point lower bound on the error of a restricted positive
relaxation model. The [first study](../../../../successors/passive-relaxation-v1/results/study.json)
and [independent audit](../../../../successors/passive-relaxation-v1/results/audit.json)
retain all 18 previously exposed LFP traces, 25,938 voltage samples and three
windows per trace: 54 fits and 40,014 overlapping window/sample checks.

At an authored uniform error allowance of 1 mV, 12 of 18 complete 0..24 h
records admit a decreasing convex oriented interpolant, compared with 17 of 18
for 12..24 h and 18 of 18 for 23..24 h. At 0.1 mV those counts are 0, 2, 8;
at exactly zero they are 0, 1, 7. All 162 budget screens remain:
65 SHAPE_COMPATIBLE_ONLY and 97 POSITIVE_RC_SHAPE_REFUTED_FOR_BUDGET.
Overlapping windows and alternate
budgets are sensitivity views of the same records, not independent replicates.

| Window | Fits | Compatible at 0 mV | Compatible at 0.1 mV | Compatible at 1 mV |
| --- | ---: | ---: | ---: | ---: |
| full_0_24h | 18 | 0 | 0 | 12 |
| tail_12_24h | 18 | 1 | 2 | 17 |
| tail_23_24h | 18 | 7 | 8 | 18 |

The premise is `y=L+sum A*exp(-t/tau)`, with nonnegative amplitudes and positive
constant time constants; y=V after charge and y=-V after discharge. It implies
y'<=0 and y''>=0. A passive circuit alone does not imply same-sign initial
modal voltages, and a conditioning label does not establish this premise.
Passing the shape condition is insufficient for a nonnegative RC realization
or completely monotone response. Neither RC existence nor equilibrium is fitted.

The 0/0.1/1 mV allowances are authored deterministic sensitivities, not calibrated
instrument accuracy, displayed-digit uncertainty, physical model error or
statistical coverage. Refusal is conditional on the declared model, exact
printed clock coordinates and total uniform error allowance. It does not
identify whether timing, noise, mixed polarizations or another mechanism is
responsible. A compatible last hour supplies no equilibrium error bound.

## Every source-window optimum

Each cell is an outward enclosure of the exact minimum uniform shape error
in mV. Exact rationals, orientation, sample counts and dual witnesses are in
the [54-fit table](passive-relaxation-fits.csv); all [162 budget views](passive-relaxation-budgets.csv)
and 638 [source knots](passive-relaxation-knots.csv) remain available. Source
ordinals select windows 0, 720, 1380 through 1440; calculations use the printed
times, never replacement nominal-minute coordinates.

| Trace | Full 0..24 h | Tail 12..24 h | Tail 23..24 h |
| --- | --- | --- | --- |
| apr_charge:SOC:20 | [0.806100, 0.806101] | [0.806100, 0.806101] | [0.500000, 0.500000] |
| apr_charge:SOC:40 | [0.769157, 0.769158] | [0.618670, 0.618671] | [0.500000, 0.500000] |
| apr_charge:SOC:50 | [0.714285, 0.714286] | [0.500000, 0.500000] | [0.000000, 0.000000] |
| apr_charge:SOC:60 | [0.691460, 0.691461] | [0.500000, 0.500000] | [0.000000, 0.000000] |
| apr_charge:SOC:80 | [0.736486, 0.736487] | [0.716049, 0.716050] | [0.500000, 0.500000] |
| apr_charge:SOC:100 | [0.710280, 0.710281] | [0.635972, 0.635973] | [0.000000, 0.000000] |
| apr_discharge:SOC:0 | [66.175000, 66.175001] | [0.156250, 0.156250] | [0.109210, 0.109211] |
| apr_discharge:SOC:20 | [19.500000, 19.500001] | [0.120312, 0.120313] | [0.091666, 0.091667] |
| apr_discharge:SOC:40 | [3.250000, 3.250001] | [0.108007, 0.108008] | [0.000000, 0.000000] |
| apr_discharge:SOC:50 | [0.746355, 0.746356] | [0.500000, 0.500000] | [0.500000, 0.500000] |
| apr_discharge:SOC:60 | [2.050000, 2.050001] | [0.105147, 0.105148] | [0.000000, 0.000000] |
| apr_discharge:SOC:80 | [4.525000, 4.525001] | [0.050000, 0.050000] | [0.000000, 0.000000] |
| bse_charge:SOC:50 | [0.604651, 0.604652] | [0.000000, 0.000000] | [0.000000, 0.000000] |
| bse_charge:SOC:60 | [0.864792, 0.864793] | [0.694864, 0.694865] | [0.500000, 0.500000] |
| bse_charge:SOC:100 | [0.811431, 0.811432] | [0.790017, 0.790018] | [0.500000, 0.500000] |
| bse_discharge:SOC:0 | [1.773831, 1.773832] | [1.773831, 1.773832] | [0.500000, 0.500000] |
| bse_discharge:SOC:50 | [1.000000, 1.000000] | [1.000000, 1.000000] | [0.500000, 0.500000] |
| bse_discharge:SOC:60 | [0.853316, 0.853317] | [0.500000, 0.500000] | [0.500000, 0.500000] |

The full-record 1 mV refusals are APR discharge at nominal SOC 0/20/40/60/80
and BSE discharge at nominal SOC 0. BSE discharge 50 has exact minimum 1 mV and
is admitted at equality. The largest full-record lower bound is about 66.175 mV;
the smallest is about 0.604651 mV. No curve or early point was removed to reduce
these requirements. Only BSE discharge 0 still exceeds 1 mV over 12..24 h.

## A worked primal/dual obstruction

For APR discharge 0, the first three source voltages at nominal minute ordinals
0, 1, 2 are 2.0123, 2.0123, 2.277 V. The exact printed hour coordinates are 0,
166666666666667/10000000000000000 and333333333333333/10000000000000000.
Discharge's positive-mode premise requires concave increasing V, so its middle
point must lie above the source-time-weighted endpoint chord, allowing error.
The unchanged first two values followed by the larger third value violate that
condition. The convex dual for y=-V gives the exact optimum
441166666666667549/6666666666666660000 V, enclosed by
[66.175000, 66.175001] mV. This is a source-point/model contradiction under
the specified allowance, not a diagnosed measurement or battery defect.

For every fit, the primary constructs the greatest decreasing convex minorant
M and sets `eta*=max(y-M)/2`. The shifted curve M+eta* is a feasible primal
certificate. A maximum-gap source chord or preceding minimum gives a dual
inequality requiring at least eta*. The audit independently checks both and
every source point and slope, without reconstructing the primary hull algorithm.
Thus the optimum is global for this shape class rather than a local curve fit.
Piecewise-affine primal certificates are not themselves admitted RC spectra.

## Why a small late change does not determine the asymptote

For any already passive positive-mode curve, adding
`c*exp(-t/tau)-c` preserves its start and the same model class, while shifting
its oriented asymptote by -c. On 0..T the curve departure is at most
`c*T/tau`. Choosing tau=c*T/epsilon limits it to epsilon. A starting data fit
needs enough error slack to preserve its original allowance; no source passive
fit or slack is inferred from the shape result.

The 27 [authored slow-mode controls](passive-relaxation-slow-modes.csv) retain
all 1/5/10 mV shifts, 0.01/0.1/1 mV allowances and 1/12/24 h horizons.
For example, a 10 mV asymptote shift with tau 24000 h changes a 24 h window
by only [0.009995001666, 0.009995001667] mV. The 24000 h constant is an illustrative
unbounded-class choice, not a physically inferred timescale. No alternative
fit to any measured source trace, exact noiseless alias, equilibrium interval,
intrinsic hysteresis estimate or physical amplitude/voltage prior is claimed.
Independent bounds use positive-exp reciprocals versus an alternating series.

Slow relaxation has physical model motivations in the
[Kirk, Please and Chapman abstract](https://arxiv.org/abs/2104.12626), which
discusses a particle-size-distribution mechanism in its own modeled cells.
Only that abstract was inspected; its model and parameters are not transferred
to these LFP records. The abstract is background, not validation of our premise.

## Evidence, attribution and remaining boundary

The source is Voicila, Enache, Vilciu and Seritan's
[24-hour raw OCV dataset](https://doi.org/10.21227/651q-8v82), accessed through
the existing [seven pinned Git bodies](../../../../successors/ocv-relaxation-v1/acquisition.json)
from BulyK47/battery-datasets commit ec8f3f3bc0898bb440432cb11a434250d6bcbb0c.
Its retained README/LICENSE declare CC-BY-4.0. The four CSVs, publisher metadata,
18 canonical trace hashes and all earlier finite-rest findings remain unchanged;
no new source download or copy was made. Source attribution and provider-reported
unsigned commit association remain distinct from independent physical provenance.
The original workbook/Header and measurement uncertainty were not reviewed.

Twenty-four authored controls pass on Python 3.11/3.12. Four phase replays
reproduce exact first bytes. Separate Decimal parsing reconstructs all 25,938
source voltage values; 54 dual optimality witnesses, 40,014 primal point bounds,
39,960 nonpositive slope checks and 39,906 convex slope comparisons pass. All 27
slow-mode enclosures pass independently. Twelve complete-report corruptions
are refused; five FND artifacts refuse 15 structured payload, producer and unit
changes. The [owner verification](passive-relaxation-verification.json) records
all 881 CSV rows/6,778 cells, source bindings and preservation.

The native 25 tests pass per runtime, and the original read-only verifier replays
8 pilot/816 main attempts, independently accounts 816 main rows and rechecks 31 FND
envelopes. Its 632 feasible/184 infeasible/0 invalid outcomes and all earlier
voltage-transfer failures remain. No hardware, operating authority, energy or
pack performance is established. No source export/fresh installation was run
under the failing storage reserve; no dependencies or environments were installed.

Next: independent source-clock/conditioning/metrology review, then justified
deterministic error and relaxation-spectrum/temperature constraints before a
physical RC or equilibrium inference. Nominal SOC and battery labels do not
authenticate lithium inventory, stoichiometry, physical replicates or matched
charge/discharge state. Recovered-laptop data remain unmerged pending provenance.
