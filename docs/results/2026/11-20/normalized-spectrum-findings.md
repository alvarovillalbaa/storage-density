# All ten open 1 mV spectrum roles resolved

Last updated: 2026-11-20

The [endpoint-normalized successor](../../../../successors/normalized-spectrum-v1/README.md)
closes every ten whole-trace 1 mV role left unresolved by continuum-dual-v1:
**nine new finite positive-spectrum witnesses and one exact nonattainment
exclusion**. The eight already closed parent roles remain accepted pinned
evidence. All eighteen source curves / 25,938 voltage samples remain unchanged.

The new witnesses certify the maximum error over every one of their 1,441
retained source points. Their error upper bounds, rounded outward, are:

| Trace | Certified error upper, mV |
| --- | ---: |
| APR charge / SOC 20 | 0.836194 |
| APR charge / SOC 40 | 0.795997 |
| APR charge / SOC 50 | 0.772967 |
| APR charge / SOC 60 | 0.755928 |
| APR charge / SOC 80 | 0.781069 |
| APR discharge / SOC 50 | 0.801873 |
| BSE charge / SOC 50 | 0.696032 |
| BSE charge / SOC 60 | 0.866442 |
| BSE discharge / SOC 60 | 0.884699 |

Read the [exact role table](normalized-spectrum-roles.csv) and
[finite-mode table](normalized-spectrum-modes.csv). The nine initial discovery
rounds suffice; no later enrichment is needed. All 68 finite-mode roles are
explicit. Eight discovery closure modes are replaced with strictly finite
positive rates before checking; no zero/infinite rate is admitted as a primal.
Some explicit rates are faster than the old one-minute catalogue endpoint.
These are mathematical witnesses, not physically identified time constants,
resistances, capacitances or a demonstrated battery improvement.

The separate BSE discharge / SOC 50 case contains an exact 2 mV rise in the
oriented source values. A nonincreasing fit with error at most 1 mV would have
to tie at the critical pair. Every nonzero finite positive-rate mixture is
strictly decreasing, while a constant cannot cover the full source range.
Therefore the declared class has no realization at this budget. This does
**not** establish a strictly positive gap above 1 mV or the value of the global
infimum. The wider old upper bound remains; see the
[boundary table](normalized-spectrum-boundaries.csv).

The full eighteen-role disposition is now eleven witnessed, six inherited
all-rate exclusions and one new boundary nonattainment exclusion, with zero
unresolved 1 mV role. Other time windows and budgets retain their original
results. The [complete report](../../../../successors/normalized-spectrum-v1/results/study.json)
carries all 12,969 new pointwise prediction intervals and 16,480 continuous
rate cells. Their [prediction table](normalized-spectrum-predictions.csv) and
[cover table](normalized-spectrum-covers.csv) expose every retained role.

The independent audit uses separate positive-series/reciprocal exponential
bounds and checks every pointwise finite-mode enclosure and every finite/
infinite rate cell without importing the primary kernel or floating optimizer.
Seven repair gaps remain open but give valid conservative lower bounds; no
global minimax optimum is asserted. All nine feasibility decisions follow from
actual finite primals, not success of a floating solver or finite-grid failure.

Twenty authored controls per runtime, four exact certificate-phase replays,
fourteen actual report-corruption refusals and five derived FND artifacts with
fifteen tamper refusals pass. Certificate replay reuses captured proposals;
floating discovery is not rerun or claimed identical across interpreters.
All 29,562 CSV rows / 181,199 cells reproduce. Native checks retain 25 unit
tests per runtime, 824 attempts, independent accounting of 816 main rows and
31 FND records. See the [owner receipt](normalized-spectrum-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-20/normalized-spectrum-verification.json).

These are retrospective fits/exclusions at the recorded points for a declared
positive-mixture class. No physical passivity violation, RC identification,
equilibrium, calibrated voltage uncertainty, between-sample error or prospective
prediction is established. Very slow normalized modes can imply extreme
original amplitudes/intercepts; they have no physical parameter admission.
The source/workbook metrology and processing-history gates stay open. Next
scientific work must distinguish realizability from rate identifiability and
test any physically bounded parameter family separately. No source, frozen
outcome, hardware, operation, publication or recovered-laptop merge was changed;
installation and fresh source export remain storage-gated.
