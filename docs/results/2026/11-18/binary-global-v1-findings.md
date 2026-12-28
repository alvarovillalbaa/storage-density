# Binary global PR bounds: first outcome remains indeterminate

The [frozen successor](../../../../successors/binary-global-v1/README.md) attempts
an epsilon supporting-plane bound over all O2/water compositions and all physical
molar volumes for the six exposed parent PR candidates. All six first outcomes
are `INDETERMINATE_BUDGET`. No global candidate-gap value or global phase
certificate is reported. The [earlier finite coexistence results](oxygen-vle-v1-findings.md)
and their empirical disagreements remain unchanged.

The registered tolerance is 0.000001 in Gibbs/RT. Each case reaches its cap of
8,191 evaluated cells, for 49,146 visits in total. The first capture records
24,554 accepted compact-domain leaves and 44 unresolved cells. The analytic
tail inequalities pass at both volume extremes. Pending cells cover a substantial
part of the compact composition/w domain; w is ln(v/b-1).

| Parent observation | Interaction k | Accepted leaves | Unresolved cells | Unresolved compact x/w area | Maximum path depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| water-25 | -0.05 | 4093 | 6 | 52.150% | 30 |
| water-25 | 0 | 4091 | 10 | 52.167% | 30 |
| water-25 | +0.05 | 4092 | 8 | 52.019% | 30 |
| water-26 | -0.05 | 4092 | 8 | 53.125% | 28 |
| water-26 | 0 | 4093 | 6 | 54.858% | 28 |
| water-26 | +0.05 | 4093 | 6 | 55.029% | 28 |

The [CSV](binary-global-results.csv) retains exact rational area fractions and
serialized tail bounds. These area fractions describe the authored transformed
rectangle, not probabilities, a uniform measure of physical states or a physical
volume fraction. Every unresolved set includes the entire x>=0.5 half of that
rectangle. The depth cap of 40 is not reached. Depth-first allocation spends its
visit budget in part of the low-O2 domain before covering the remaining domain.
The outcome establishes a limitation of this registered allocation and bounds;
it does not establish model instability or global stability.

The [derivation](../../../../successors/binary-global-v1/reference.md) includes
two equivalent Helmholtz/Legendre expressions, convex entropy endpoint limits,
outward interval Taylor bounds, a Hessian-based convex lower bound and analytic
tail inequalities. Both expressions share the 64-digit Decimal and interval
automatic-differentiation kernel. Their agreement does not provide a second
independent interval implementation or a machine-checked formal proof.

Development uses exact rational T1 checks and a T2 ideal excluded-volume fixture
with a known all-domain minimum; 13 tests pass in each existing Python runtime.
The [preseal failure](binary-global-development-failure-01.json) preserves the
spurious zero-denominator interval and the test's ambient-precision error, both
corrected before the freeze and before any registered-fluid evaluation. First
claims and [capture receipt](binary-global-capture.json) remain exclusive. The
8,271,081-byte report stays within the registered 8,388,608-byte limit.

The [interval audit](../../../../successors/binary-global-v1/results/independent.json)
passes 73,720 checks, including recalculation of both expressions on every
accepted leaf. It records zero certified cases. The [exact readback](binary-global-exact-readback.json)
passes 24,638 rational predicates. The [original report and audit](binary-global-replay.json)
are reproduced byte for byte in Python 3.11 against the original Python 3.12
outputs. All 15 stage files retain their hashes, bytes and integer-string
nanosecond modification times across verification.

The [nine report perturbations](binary-global-forgeries.json) are refused.
One malformed global promotion with a null numeric gap raises `TypeError`;
this is a refusal, not a structured-error guarantee. An [additional promotion](binary-global-clean-claim-forgery.json)
with a numeric gap is explicitly rejected for unresolved regions and incomplete
certified-tree visit count. Ten negative payloads are therefore checked. The
[native suite](binary-global-native-checks.json) retains 25 passing tests,
824 replayed attempts, 816 independently accounted pack rows and 31 legacy
FND envelopes. The [new FND envelope](binary-global-fnd.json) and three tamper
denials validate raw integrity and structure only. The [owner receipt](binary-global-verification.json)
binds code, results, checks and preserved earlier evidence.

Source conditions, means and phase solutions are exposed and reused. No new
measurement, fitted interaction, holdout or source-processing reproduction is
introduced. The PR physical-accuracy gaps, original vapor-chart/water-pressure
reduction, raw repeats and temperature scale remain unresolved. No reaction,
additional species, kinetics, observed phase amount or device claim follows.

A later attempt needs a new version and deviation record. It can compare a
different allocation of the fixed domain or sharper interval bounds after
explicitly acknowledging these exposed outcomes. The v1 budget and failed
completion outcome remain immutable. A review of the interval derivation and
an independent implementation would strengthen the trust boundary. Independent
mixture observations and reconstruction of the original experimental processing
remain necessary for physical validation.

Storage Guard reports 15.6 GiB free against a 34 GiB requirement for large work.
Only bounded stdlib calculation and existing read-only runtimes are used. No
installation, source export, fresh-installation, branch, commit, push, PR,
deployment or physical operating authority is created.
