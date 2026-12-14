# Continuous gradient thresholds in the closed EN02 functional

The [frozen successor](../../../../successors/gradient-thresholds-v1/README.md)
certifies 18 open intervals of dimensionless gradient stiffness b in which the
uniform state is a strict local minimum and an admissible field has lower
energy. This extends the earlier discrete exclusions to continuous intervals.
It adds no measurements and changes none of the 1,470 source classifications.

The [theory](../../../../successors/gradient-thresholds-v1/reference.md) defines
the all-field critical stiffness separately from the finite catalog threshold.
For a plateau/ramp family, DeltaE=C+A*tau+b*g/tau. Maximizing
(-C*tau-A*tau²)/g on the complete admissible width interval yields the family
threshold without sampling b. A rational width supplies its lower witness;
an independently checked quadratic dual bounds every width from above.

## Full outcomes

All 147 interaction/mean views and all 44,100 endpoint-pair slots remain:
14,308 eligible families and 29,792 inventory refusals. Among eligible families,
5,356 have positive thresholds and 8,952 have no positive threshold. All
threshold intervals are narrower than 1e-16 in the stated model arithmetic.
There are 18 certified bands and 129 views with no band in this catalog;
the latter do not exclude bands arising from other admissible fields.

| Interaction w | Views | Certified bands | Exact zero all-field threshold | Exact positive threshold | All-field threshold still enclosed |
| --- | --- | --- | --- | --- | --- |
| 0 | 21 | 0 | 21 | 0 | 0 |
| 1 | 21 | 0 | 21 | 0 | 0 |
| 2 | 21 | 0 | 21 | 0 | 0 |
| 201/100 | 21 | 0 | 18 | 1 | 2 |
| 3 | 21 | 6 | 4 | 1 | 16 |
| 4 | 21 | 6 | 2 | 1 | 18 |
| 6 | 21 | 6 | 0 | 1 | 20 |

The 87 exact-zero and four exact-positive all-field scalar thresholds recover
accepted entropy/Poincare and small-amplitude theory. The four positive values
are 1/50, 2, 4 and 8 at mean 1/2. Fifty-six all-field thresholds remain enclosed,
often with a substantial gap; the catalog threshold is not their exact value.

## Concrete continuous bands

Each row below applies at both reflected means. The displayed upper endpoint
is rounded down from the certified lower bound, so the displayed OPEN interval
is a conservative subset of the certified band. Both endpoints are excluded.
The final column rounds the catalog upper bound outward; it is not an
all-field critical boundary.

| w | Mean m and 1-m | Lower endpoint | Safe upper endpoint | Catalog upper bound |
| --- | --- | --- | --- | --- |
| 3 | 1/10 and 9/10 | 0 | 0.000087664622 | 0.000087664623 |
| 3 | 3/20 and 17/20 | 0 | 0.027054522774 | 0.027054522775 |
| 3 | 1/5 and 4/5 | 0 | 0.169009772909 | 0.169009772910 |
| 4 | 1/20 and 19/20 | 0 | 0.001711786863 | 0.001711786864 |
| 4 | 1/10 and 9/10 | 0 | 0.074878776592 | 0.074878776593 |
| 4 | 3/20 and 17/20 | 8/51 | 0.431541895962 | 0.431541895963 |
| 6 | 1/100 and 99/100 | 0 | 0.000277959959 | 0.000277959960 |
| 6 | 1/20 and 19/20 | 0 | 0.084846127889 | 0.084846127890 |
| 6 | 1/10 and 9/10 | 8/9 | 0.956784803271 | 0.956784803272 |

For w=4 and m=3/20 (view w5:x3), endpoints 1/20 and 11/20 give
the actual width
1670271762174928835154837194/5154083476824717930851984645.
The fixed-width field has lower energy for every b below the certified lower
threshold, while b>8/51 makes the uniform first Hessian positive. In particular,
the previous b=2/5 exclusion lies strictly inside this band. The reflected
view w5:x17 has endpoints 9/20 and 19/20. The all-field critical value is only
enclosed above by 3.043996984606 here; that large gap remains unresolved.

## Verification and limits

The [study](../../../../successors/gradient-thresholds-v1/results/study.json),
[compressed profiles](../../../../successors/gradient-thresholds-v1/results/profiles.json.gz),
[separate audit](../../../../successors/gradient-thresholds-v1/results/audit.json)
and [analysis](gradient-thresholds-analysis.json) retain every outcome.
The five CSV exports rejoin all 50,713 rows and 698,093 cells to these records.
The audit checks 14,308 whole-width upper duals, 5,356 actual-width lower
witnesses and inventory identities, 175 potentials, 2,100 integral cards,
300 gradient cards and 21 entropy-support cards. Its logarithm/pi/curvature
arithmetic and quadratic supports import no new primary threshold optimizer;
source and written theory remain shared, with no formal proof-checking claim.

Thirty development controls, four exact new phase replays, four exact parent
phase replays and the 25 native controls pass on Python 3.11 and 3.12. Twelve
corrupted domain reports and 18 FND envelope tamper cases are refused. Six
dimensionless FND artifacts exchange hashes with the contracts repository;
no FND source changes or cyclic imports are needed. The original 1,072 global,
288 unstable, 18 strict-local/non-global and 92 unresolved source labels remain.
Earlier failures and all six stationary numerical sign indeterminacies remain.
The first workspace closure also retained a
[navigation-check failure](gradient-thresholds-closure-attempt-1.json): the old
link reader misread an indented formula as a link. Its successor skips code
blocks; the frozen scientific reference and results were not edited.

The [owner receipt](gradient-thresholds-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/gradient-thresholds-verification.json)
record bounded execution and preservation. Storage Guard failed its reserve;
the study used existing runtimes without installations, environments, builds,
source-tree copies or fresh-install proof. The portfolio objective stays active.

These are variational results in an authored dimensionless functional. No
kinetics, barrier, lifetime, hysteresis, OCV, particle-size calibration, battery
prediction, chemistry ranking, nonuniform global optimizer or physical phase
map is established. The next unresolved mathematical question is how much the
56 all-field intervals can be tightened with richer admissible fields or
stronger all-field bounds. Physical validation remains a separate gate.
