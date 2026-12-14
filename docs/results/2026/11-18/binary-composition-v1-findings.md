# Enclosed phase compositions for six fixed binary PR models

The frozen [binary-composition v1 study](../../../../successors/binary-composition-v1/README.md)
encloses a unique model equilibrium phase pair for each of the six retained
oxygen/water cases. Both composition boxes have radius at most 0.1% of the
respective parent candidate fraction. The statement concerns global minimizers of the
specified additive, nonreacting binary PR Gibbs model at fixed T, external P
and species totals. It applies at the constructed midpoint bulk and over the
guaranteed inner coexistence interval. It does not determine physical phase
compositions, exact point coordinates or experimental phase amounts.

The [original stationary calculation](oxygen-vle-v1-findings.md),
[indeterminate global v1 attempt](binary-global-v1-findings.md) and
[complete epsilon-bound v2](binary-global-v2-findings.md) remain unchanged.
This successor adds strict exterior separation and convex cores; it does not
convert the earlier energy tolerance directly into a composition tolerance.
All six conditions, parameter cards, guides and earlier outcomes were exposed
before this exploratory derived study. No new physical observation, holdout,
interaction fit or temperature-scale correction is introduced.

The first three rows use nominal 513.85 K and 6.7 MPa; the other three use
561.15 K and 12.3 MPa. Row identifiers retain the published-mean provenance;
the intervals below are model outputs. Composition is oxygen mol/mol.
The vapor weight is a fraction of total moles at the constructed midpoint
bulk, not a mass/volume fraction or an observed amount. Display bounds are
rounded outward; the [CSV](binary-composition-results.csv) and
[study](../../../../successors/binary-composition-v1/results/study.json)
retain exact rational intervals.

| Source row | T (K) | kij | Liquid O2 fraction | Vapor O2 fraction | Vapor mole weight | Considered cells |
| --- | --- | --- | --- | --- | --- | --- |
| 25 | 513.85 | -0.05 | [0.003001969, 0.003007980] | [0.4262404, 0.4270938] | [0.4994934, 0.5005077] | 418 |
| 25 | 513.85 | 0 | [0.002654228, 0.002659543] | [0.4271978, 0.4280531] | [0.4994942, 0.5005068] | 436 |
| 25 | 513.85 | 0.05 | [0.002347034, 0.002351734] | [0.4281835, 0.4290408] | [0.4994949, 0.5005061] | 443 |
| 26 | 561.15 | -0.05 | [0.007748486, 0.007764000] | [0.3047945, 0.3050088] | [0.4998068, 0.5001934] | 670 |
| 26 | 561.15 | 0 | [0.007067387, 0.007081537] | [0.3055681, 0.3061799] | [0.4994768, 0.5005243] | 597 |
| 26 | 561.15 | 0.05 | [0.006446934, 0.006459841] | [0.3065916, 0.3072055] | [0.4994790, 0.5005221] | 574 |

Eleven composition cores attain the registered 0.1% radius. The vapor core
at row 26, kij=-0.05 is clipped by the parent-leaf margin to about 0.03513%;
its transformed-volume radius is also clipped. This follows the frozen
geometry rule, with no outcome-driven change. The exact coexistence interval
guaranteed for each bulk composition is
[liquid-box upper, vapor-box lower]. No two-phase claim is extended to bulk
compositions outside it. Molar-volume enclosures also order the dense and
vapor states in all six cases. The ±0.1% composition radius uses the retained
candidate as denominator; it is not a statistical or physical error bar.

For the explicitly fixed numerator N*=K_parent*x_parent, the inverse-liquid-
composition proxy K=N*/x has ratio [1000/1001,1000/999] to its serialized
parent reference in every case. Its percentage change lies in
[-100/1001,100/999] percent, hence its magnitude is below 0.101%. Every other
processing factor is frozen. This narrow numerical contribution does not
bound physical Henry error or reconstruct the unknown original experimental
reduction. The earlier nominal source-mean differences remain -57.26% and
-45.74% on the zero card under the explicit PR/IAPWS substitutes.

The [derivation](../../../../successors/binary-composition-v1/reference.md)
uses anchored Taylor bounds with enclosed nonzero gradients, a positive
Hessian on the entire interpolation hull and independent exact minimization
of constrained quadratics. A complete exterior partition proves F>=1e-12.
Core bounds give a stronger global lower bound; the feasible candidate gaps
are below 4e-41 Gibbs/RT in these six serialized models. These extremely small
numbers concern the rounded mathematical objective and plane, not physical
accuracy. The compactness, two-phase reduction, support-line separation and
strict-convexity argument establishes the enclosed pair under its stated
assumptions. It is not an independent formal proof checker. Closed analytical
and AD routes share the retained directed Decimal/PR kernel.

The computation considers 3,138 cells and retains 3,135 terminal cells, with
zero unresolved regions. Of those leaves, 2,973 reuse pinned positive v2
exclusions, 150 contain freshly calculated exterior bounds and 12 are convex
cores. The producer makes 153 fresh exterior evaluations including three
subdivided nodes. Both numerical channels check each fresh claim. Inherited
claims are checked against the admitted source proof and are not reported as
fresh calculations or independent confirmation. Each case remains below
the frozen 8,191-cell cap; the compact report is 1,054,922 bytes below 8 MiB.

Verification evidence:

- [Preseal development](../../../../successors/binary-composition-v1/development.json):
  22 T1/T2 tests pass in each existing Python 3.12.14 and 3.11.16 runtime.
  Controls include a known quartic double well, a genuine single well and
  nonzero guide gradients; no fresh registered-case calculation precedes freeze.
- [Independent audit](../../../../successors/binary-composition-v1/results/independent.json):
  19,213 checks, six admitted model pairs, 2,973 inherited claims checked and
  150 fresh terminal claims recomputed, with no errors.
- [Exact readback](binary-composition-exact-readback.json): 9,486 rational
  coverage, lever, proxy and ordering predicates pass.
- [Replays](binary-composition-replay.json): original study and audit bytes
  reproduce exactly in Python 3.11.16 after capture in 3.12.14; all 16 stage
  files retain raw hashes, sizes and string nanosecond timestamps.
- [Scientific negative controls](binary-composition-forgeries.json): eleven
  perturbed certificates receive structured rejection, including physical-
  Henry promotion, proof relabeling and incomplete-partition promotion.
- [FND checks](binary-composition-fnd.json): one new envelope and three tamper
  denials pass in the existing compatible 3.12 runtime. FND checks artifact
  structure/integrity, not physics; no 3.11 FND execution is claimed.
- [Native verification](binary-composition-native-checks.json): 25 tests,
  824 replayed attempts, 816 independent pack ledgers and 31 old FND records
  pass. [Runtime origins](binary-composition-runtime-imports.json) confirm the
  same retained interval/model modules in both runtimes.
- [Presentation correction](binary-composition-presentation-correction.json):
  an unfrozen CSV generator initially used the wrong leaf-kind label and
  displayed zero fresh claims. The draft is retained; the corrected CSV shows
  150. Frozen code, study and audit were unaffected.
- [Localization wording correction](binary-composition-localization-presentation-correction.json):
  the draft prose stated all radii were exactly 0.1%; one vapor core is
  narrower under the registered clipping rule. The first verification draft
  is retained. Final prose uses at most 0.1%; exact frozen intervals are unchanged.

The [freeze](../../../../successors/binary-composition-v1/freeze.json) binds
11 new local files; the [source contract](../../../../successors/binary-composition-v1/source-contract.json)
pins 220 reused files. The [owner receipt](binary-composition-verification.json)
records their live readback and preservation. Earlier failures, negative
comparisons and first outcomes retain their original meaning.

Original vapor-chart/water-pressure reduction, raw replicates, temperature
scale, IAPWS fit-family overlap and independent mixture data remain missing.
Independent review of the new derivation and a separate arithmetic/model
implementation are still valuable. No continuous T/P/interaction envelope,
reactive/ternary equilibrium, kinetics, hardware performance or operating
authority follows. Other owners, including AE-03, receive no calibration.

Storage Guard reports 23.0 GiB free against the 34 GiB large-operation
requirement. Work uses bounded stdlib computation and existing read-only
runtimes. No environment, dependency, source export, fresh installation,
branch, commit, push, PR, deployment or physical operation is created.
