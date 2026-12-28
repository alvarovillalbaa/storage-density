# Maximum relaxation time changes what finite-rest points can exclude

Version `en02/intercept-cap/1.0.0`,2026-11-20. The
[protocol](../../../../successors/intercept-cap-v1/protocol.json),
[derivation](../../../../successors/intercept-cap-v1/reference.md),
[study](../../../../successors/intercept-cap-v1/results/study.json),
[audit](../../../../successors/intercept-cap-v1/results/audit.json) and
[verification](intercept-cap-verification.json) retain the complete matrix.

There are10 new capped-class refutations beyond the older decreasing/convex
shape exclusions. These concern arbitrary finite positive-exponential sums
with all time constants below an authored cap,not merely the parent's fixed
7/13mode dictionaries. Removing the cap permits an unbounded-intercept
construction in92 strictly admitted parent/budget roles. Eighteen admitted
roles have no certified positive slack and remain unconstructed.

## Data and new necessary condition

All18 exposed LFP traces,25,938 unique reported samples and three overlapping
windows remain. Source attribution:Voicila,Enache,Vilciu,Seritan(2026),
[DOI10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82),
[CCBY4.0](https://creativecommons.org/licenses/by/4.0/). The original bodies
remain at the [source owner](../../../../successors/ocv-relaxation-v1/README.md).
New bounds and constructed examples are derived modifications without endorsement.
No source was newly acquired or copied;unread workbook/Header,serial identity,
conditioning/temperature/current and independent clock/voltage metrology remain
unreviewed. Source labels are not authenticated physical specimen counts.

For oriented g(u)=L+sum A*exp(−u/tau),A>=0 and0<tau<=C,put r=exp(−u/C).
At every positive-time point:

```text
L >= (y(u)-B-r*(y(0)+B))/(1-r),
L <= min_i(y_i+B).
```

The lower bound maximizes over every retained noninitial point after enclosing
the true r. Empty intersection refutes this capped class under the authored
budget. Nonempty intersection alone does not prove a curve exists,and is not
claimed to be a sharp feasible set. An admitted parent witness proves existence
only when all its nonzero time constants satisfy that cap. Independent shape
exclusions remain separate applicable evidence.

## Complete capped-class outcomes

All54 source windows ×3 error budgets(0,0.1,1mV) ×4 caps remain:648 unique
class cards. Each cap has162 cards across the same18 curves and overlapping
windows. The different roles are not independent physical specimens.

| Maximum tau,h | Refuted by new intercept condition | Refuted by reused shape condition after that check | Admitted parent witness | Necessary interval only |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 101 | 4 | 42 | 15 |
| 4 | 83 | 16 | 43 | 20 |
| 16 | 49 | 48 | 47 | 18 |
| 64 | 43 | 54 | 55 | 10 |
| Total | 276 | 122 | 187 | 63 |

In total398 cards are excluded:388 already fail the broader shape lower bound,
plus10 additional cap-specific exclusions. Eight new exclusions use C=1h and
two use C=4h;all use B=1mV. There are63 unresolved realization questions.
The [full table](intercept-cap-classes.csv),[36 groups](intercept-cap-groups.csv)
and [all373 admitted witness links](intercept-cap-parent-witnesses.csv) retain
every card,including shared witnesses and every negative/open result.

For example,`apr_charge:SOC:20`,full24h,B=1mV,C=1h has necessary lower
L>=3.251703275V and upper L<=3.249000000V. The exact gap exceeds2.703275mV.
Its old shape minimum is approximately0.806100mV,so shape alone did not exclude
this role. The active lower/upper source indices are285 and1381. Exact rationals
are in the [analysis](intercept-cap-analysis.json);these are conditional
mathematical bounds,not a diagnosis of a physical cell or its mechanism.

## Short tails amplify the cap assumption

The two-endpoint lower formula has independent endpoint-box amplification
(1+r)/(1−r),where r=exp(−T/C). For C=64h,the enclosed factors are:

| Window horizon,h | Amplification enclosure |
| ---: | --- |
| 24 | [5.395687337,5.395687338] |
| 12 | [10.697898371,10.697898372] |
| 1 | [128.002604153,128.002604158] |

For the1h endpoint formula,a1mV authored endpoint half-width therefore contributes
about128mV of algebraic half-width. This is not a sharp all-point intercept
interval,measurement uncertainty,a confidence level or an identified physical
noise/circuit parameter. All12 horizon/cap conditioning cards remain in the
[conditioning table](intercept-cap-conditioning.csv).

## Source-bound uncapped families,and the zero-slack exception

All324 parent catalogue/budget roles remain:92 have strict certified slack,
18 are admitted with zero slack and214 have no admitted catalogue witness.
The [role table](intercept-cap-parent-roles.csv) distinguishes these states.
The existing generic slow-mode theorem is reused,not claimed as novel.

For a certified witness with error U<B,let delta=(B−U)/2. For ANY A>0,set
tau=max(128h,A*T/delta) and add A*exp(−u/tau)−A. The start is unchanged,the
oriented intercept decreases by A,and the entire continuous-window perturbation
is at most A*T/tau<=delta. Thus the modified source-point fit remains within B.
Arbitrary A proves oriented intercepts unbounded below in this uncapped
mathematical class;three finite0.01/0.1/1V examples per role illustrate it.
After discharge,the physical-sign intercept moves upward. All276 examples
remain in the [family table](intercept-cap-families.csv).

For example,the admitted `apr_charge:SOC:20:tail_12_24h:COARSE_7` witness at
1mV permits a0.1V asymptote shift with an added tau of about12,845.285h;its
new certified error upper is below0.907mV. Such an unrestricted example is
not a supported physical cell model or an equilibrium-voltage estimate.
Physical voltage,amplitude and time restrictions could exclude it. The argument
uses finite tolerance,not exact equality with observations. The old witness's
own certificate is at source points;only the added perturbation has the stated
whole-continuous-window bound.

For the18 zero-slack roles,no positive tolerance is forced and no construction
is issued. This does not prove their intercepts identifiable or bounded in a
broader class. A finite-catalogue rejection likewise does not by itself refute
every uncapped positive spectrum. No physical OCV,equilibrium,hysteresis,
R/Celement,chemistry ranking,specific energy or pack claim follows.

## Verification and next evidence

Twenty authored controls pass per runtime. A separate Decimal source parser,
derivative-directed fractional bounds and new rational Taylor arithmetic
rebuild479,520 pointwise cap inequalities and independently enclose8,892 true
cap coefficients. The auditor imports neither new model nor study. Four exact
phase replays pass on Python3.11/3.12. The written inequalities,Fraction,
serialization,old parsers and sources remain shared;the parent primal/dual
certificates are reused accepted evidence,not newly optimized/reproved.

Twelve actual complete-report corruptions are refused. Seven derived FND-01
artifacts pass21 unit/producer/hash tamper refusals. Seven complete CSV tables
reopen1,687 rows and30,188 cells. Readback of the already-passed corruption
receipt checks its identity and coverage;it does not reexecute those controls.

Four native checks retain25 unit tests per runtime,824 pilot/main attempts,
816 independently accounted main rows and31 FND envelopes. All1,780 old owner
files and13 frozen files retain hash,bytes and nanosecond timestamp. The
[workspace receipt](../../../../../docs/results/2026/11-20/intercept-cap-verification.json)
also preserves the previous portfolio bindings,23 nonowner statuses and96
Git identity fields;root18 unit tests and all24 `git diff --check` pass.

Next:justify maximum relaxation time,physical voltage/amplitude support and
clock/voltage/temperature/conditioning boundaries independently before using
an asymptote as equilibrium or a pack parameter. New prospective whole-trace
data and calibrated uncertainty remain separate. No new acquisition,physical
validation,installation,publication,hardware,operating authority or recovered-
laptop merge;source export/fresh installation remain storage-gated.
