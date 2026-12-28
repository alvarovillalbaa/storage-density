# Full-rest NMC relaxation requires model discrepancy

Last updated: 2026-11-21

The [complete-rest successor](../../../../successors/gitt-shape-v1/README.md)
finds that none of the 190 recorded NMC rests can match the registered
positive-amplitude relaxation class within 0.1 mV at every source point.
In the authored recovery orientation, exact minimum uniform errors for the
broader monotone-concave shape class range from approximately **0.2263 to
0.4340 mV**. At 1 mV every rest passes these necessary gates, while existence
of one positive spectrum remains unresolved. These are conditional source-point
compatibility results, not calibrated sensor errors or physical parameter limits.

## Complete cohort and exact shape proof

The already recovered source is Thenaisie, Ahmad and Lee's
[NMC811/graphite electrical dataset](https://data.mendeley.com/datasets/98thdkgp8z/1),
DOI10.17632/98thdkgp8z.1, declared CC BY4.0. All five traces and 176,320 rows
remain in their original paths. Their 190 maximal recorded rests contain
159,596 samples; all have exactly zero recorded current. This does not
authenticate physical current, switching time, serial, clock or metrology.

For each authored orientation s, the model z=sV=U-sum A exp(-rt), with A>=0
and r>0, must be nondecreasing and concave. Passivity alone does not require
nonnegative modal amplitudes; this is an additional initial-state/model premise.
The study computes the exact uniform distance to that broader shape class from
the complete rest. Sparse hull knots and matching chord/monotonicity duals prove
the minimum; the independent audit checks every interpolated point and slope.
The [derivation](../../../../successors/gitt-shape-v1/reference.md) reuses the
earlier finite shape theorem with this separately registered source cohort.

| Authored allowance | Recovery orientation: shape refuted | Shape compatible, spectrum unresolved |
|---|---:|---:|
| 0 mV | 190 | 0 |
| 0.1 mV | 190 | 0 |
| 1 mV | 0 | 190 |
| 10 mV | 0 | 190 |

The opposite orientation is excluded by shape in all 190 rests at every listed
allowance. The two orientations are sensitivity roles; this is not physical
instrument-polarity identification. Together they give 380 shape certificates,
319,192 whole-point primal checks and 1,520 run/orientation/budget screens:
1,140 shape refutations and 380 unresolved positive-spectrum realizations.

The error values are exact rational calculations on the accepted binary64
source table. They are not confidence intervals, instrument uncertainty,
physical accuracy requirements or cause identification. A compatible shape
does not identify R0, RC modes, diffusion, OCV, equilibrium or usable energy.

For example, the first rest in the 4-minute-labelled trace has the following
critical chord witness. Voltages below are rounded for display; the certificate
uses the exact accepted binary64 rationals.

| Source row | Recorded time, s | Recorded voltage, V |
|---|---:|---:|
| 189 | 189 | 4.1124 |
| 215 | 215 | 4.1145 |
| 216 | 216 | 4.1152 |

At time 215, concavity places a compatible curve above the chord with weights
1/27 and 26/27 on rows 189 and 216. That chord is about 0.5963 mV above the
middle recorded value. Allowing all three readings to move by epsilon can close
at most 2*epsilon of this gap, proving epsilon at least about **0.2981 mV**.
The stored primal curve attains the matching exact whole-rest optimum. These
three source rows explain one conditional refutation; they do not identify its
instrumental or electrochemical cause.

## Multiscale spectral result is incremental-null

The unchanged exact degree-two Hausdorff moment box solvers test every
contained source-index quartet at strides 1,10,60, for both orientations and all
four allowances. These are source indices, not asserted seconds. No source time
is snapped or interpolated. All **876,636** candidates remain in the
[mask tape](../../../../successors/gitt-shape-v1/results/quartets.csv.gz),
including **426** unequal-clock candidates. The 876,210 eligible quartets give
**3,504,840** exact local budget decisions.

The local spectral gate adds **zero** run/budget exclusions beyond the global
shape gate. This null result is retained. Intersecting all selected local
closures still does not prove one globally consistent spectrum: quartets can
require different shared voltages or measures, and closed-cone endpoint atoms
need not realize finite positive rates. No finite dictionary fit substitutes
for the missing global realization.

Every source value and allowance scales to an integer by the exact denominator
LCM, without rounding. The earlier quartet normalization failure and its
versioned correction remain unchanged. The primary calls the accepted polygon
solver; the audit calls its distinct line-intersection implementation. Both
algorithms and their producer versions are explicitly pinned and reused.

## Verification and boundaries

Twenty-four T2 controls pass in each runtime. Two independent hex parsers agree
on all 528,960 source numeric cells and every rest boundary. The full audit
verifies the 380 shape primal/dual certificates and all candidate masks using
the distinct local solver. Four exact study/audit replays pass Python 3.11/3.12.
Four summary tables retain 3,080 rows and 37,980 cells; the separate complete
candidate tape has 876,636 rows and 4,383,180 fields.

Fourteen whole-record scientific corruptions are refused. Six derived FND-01
artifacts pass with 18 tamper and three source-reference graph refusals. The
[owner receipt](gitt-shape-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/gitt-shape-verification.json)
bind exact source/code/output hashes, prior-file preservation and verification.
Final readers recheck source values, all shape proofs, every mask/source clock
and table fields; they reuse the pinned full local-geometry audit rather than
rerunning its millions of polygon decisions.

Native checks preserve 25 unit tests per runtime, 824 pilot/main attempts,
816 independent Decimal balances, 31 FND-01 records and all 632 feasible/184
infeasible native outcomes. Earlier 760 finite-delay diagnostics, source bodies,
failed protocols, negative results and all thermodynamic studies remain.

No new empirical body, measurement, source acquisition, environment, source-tree
copy, hardware action, publication or recovered-laptop merge occurred. Both
parsers share the already-decoded source table, and both spectral algorithms
share the model theorem. This is not independent physical confirmation, human
review or formal proof checking. The five rest labels are not randomized
treatments or independent cells; no causal rest-duration or chemistry comparison
is made. Separate thermal members remain unused. Fresh export and installation
remain storage-gated.

Next: retain the observed source-point/model discrepancy when defining an
identified model and justified uncertainty; resolve global positive-spectrum
realization separately at a registered budget. Physical serial, polarity,
actuator/sample timing, voltage metrology and independent specimens are required
before any parameter transfer, native admission or pack-performance claim.
