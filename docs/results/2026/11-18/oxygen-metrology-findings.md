# EN-02: continuous T/P sensitivity of the oxygen reference discrepancy

Date:2026-11-18. The [sealed successor](../../../../successors/oxygen-metrology-v1/README.md)
extends the earlier four instrument-corner evaluations to complete continuous
temperature/pressure rectangles,holding the two exposed source means and all
PR parameters/interactions fixed. Every one of the six model boxes stays
outside the unchanged20% descriptive screen.

The rectangles are nominal513.85K±2K,6.7MPa±0.068MPa and
561.15K±2K,12.3MPa±0.068MPa. These use source-listed maximum instrument errors
as a **sensitivity assumption**,not a joint measurement-coverage guarantee or
confidence interval. Nominal Celsius+273.15 conversion does not correct the
unknown original temperature scale. Other source/reduction errors remain open;
the source's estimated5.8% experimental error is not used as a pointwise bound.

| Nominal T(K) | Authored O2-water k | Continuous PR reference(GPa) | Model-minus-mean(%) |
|---|---:|---:|---:|
| 513.85 | -0.05 | [1.0056,1.0629] | [-65.80,-63.84] |
| 513.85 | 0 | [1.1389,1.2070] | [-61.27,-58.94] |
| 513.85 | 0.05 | [1.2898,1.3707] | [-56.13,-53.37] |
| 561.15 | -0.05 | [0.5839,0.6206] | [-56.75,-54.03] |
| 561.15 | 0 | [0.6424,0.6844] | [-52.42,-49.30] |
| 561.15 | 0.05 | [0.7068,0.7548] | [-47.65,-44.09] |

Displayed endpoints are rounded outward. Exact bounds are in the
[analysis](oxygen-metrology-analysis.json) and [case table](oxygen-metrology-cases.csv).
The source reported reduced means remain2.940GPa and1.350GPa. These are enclosing
ranges,not exact extrema or distributions. In the closest box,the reference
still lies at least44.09% below its mean;the20% screen is an authored diagnostic,
not a statistical acceptance interval.

All26 original mean admissions remain explicit,including24 outside the unchanged
500..600K,12.5MPa computational domain. Two distinct published means give six
mathematical models. Fourteen original-card views are retained by alias:five
of seven cards per mean change an inactive interaction and share the zero
O2-water result. Neither aliases nor1536 numerical cells add observations.
No measurement,parameter fit,untouched validation family or new-cell acquisition
is introduced.

Each16×16 partition covers its complete T/P rectangle. In512 distinct water
cells,the certificate proves a unique mechanically stable smallest-volume root
from the excluded-volume boundary through a fixed upper support. It uses
positive pressure-temperature dependence and a strictly positive lower bound
on the polynomial controlling negative volume slope. Universal root brackets
then enclose the oxygen Henry expression over each cell. The six global unions
cover1536 model cells. This is a pure-water branch certificate;it does not prove
finite-composition or global mixture phase stability.

The separate Decimal100/rational reconstruction passes107520 certificate
predicate evaluations,including repeated water proofs across the three
interactions. The unchanged parent cubic-Z kernel passes7680 point checks
using3270 distinct evaluations. Points alone do not prove continuous coverage.
Both implementations share the selected source,PR model and written derivation;
Decimal elementary-function correctness remains trusted. No formal checker or
physical uncertainty certificate is claimed.

Sixteen T2 authored controls pass per Python3.11/3.12 runtime. Four exact
network-denied capture/audit replays pass. Exact-rational result readback checks
11815 grouped predicates and78 CSV fields;ten domain forgeries and three
FND-01 envelope forgeries are refused. Six new derived FND artifacts preserve
payload hashes and applicability limits.

The native verifier passes25 tests,all8pilot+816main replays,816 independent
main-row balances,31 FND-01 records,payload/bundle checks and exact report/table/
figure comparisons. Its first attempt rejected a newly authored analysis helper
placed under the legacy frozen `scripts/*.py` glob. The
[integration deviation](oxygen-metrology-native-integration-deviation.json)
preserves that failure. Only the new helper moved into this successor;the
[passing recheck](oxygen-metrology-native-checks-v1.0.1.json) changes no native
source,input,protocol or scientific result. The post-capture
[readback helper](../../../../successors/oxygen-metrology-v1/analysis.py) is bound
by the final verification receipt,not by the earlier scientific freeze.

The [canonical verification](oxygen-metrology-verification.json) binds evidence
and preservation checks. The original Henry,finite-phase,inverse-processing and
NASA-voltage negatives remain unchanged. The comparison still contrasts a PR
infinite-dilution reference with experimentally reduced modified-Henry means,
whose vapor composition,fugacity chart and original water-pressure inputs are
not reconstructed. Persistence over this assumed T/P family therefore does not
identify physical model error or its cause,and supplies no recommended fitted
correction,chemistry ranking,device performance or operating authority.

Original reduction inputs,raw repeats,temperature-scale traceability and matched
independent mixture observations remain necessary. The registered NASA new-cell
acquisition remains pending and was not retried. Storage Guard measured17.0GiB
free versus34.0GiB required;no install,large checkout,copied source export or
fresh-install proof was attempted.
