# Six complete epsilon supporting planes for the binary PR model

The [v2 successor](../../../../successors/binary-global-v2/README.md) closes the
all-composition/all-volume supporting-plane question for the six exposed binary
O2/water PR cases at the registered numerical tolerance. The
[interval audit](../../../../successors/binary-global-v2/results/independent.json)
passes 9,200 checks and records six certified cases. Every accepted cell passes
both derivative/value channels. The complete compact-domain partition and the
analytic volume tails leave zero unresolved regions.

The statement is conditional on the retained PR model, exact serialized
parameter card, fixed 40-decimal chemical-potential planes, mathematical
derivations and shared directed-Decimal kernel. It is an epsilon model bound,
with no claim of machine-checked formal proof, exact coexistence, empirical
accuracy or physical parameter uncertainty.

| Parent observation | Interaction k | Visited cells | Final leaves | Maximum depth | Candidate global gap upper, J/mol mixture |
| --- | ---: | ---: | ---: | ---: | ---: |
| water-25 | -0.05 | 803 | 402 | 26 | 0.004273 |
| water-25 | 0 | 835 | 418 | 26 | 0.004273 |
| water-25 | +0.05 | 853 | 427 | 26 | 0.004273 |
| water-26 | -0.05 | 1307 | 654 | 28 | 0.004666 |
| water-26 | 0 | 1157 | 579 | 29 | 0.004666 |
| water-26 | +0.05 | 1111 | 556 | 29 | 0.004666 |

These are six fixed T/P/interaction cases, not a continuous temperature,
pressure or interaction-parameter envelope. Water-25 is the retained nominal
513.85 K, 6.7 MPa condition; water-26 is 561.15 K, 12.3 MPa. Parameters and
source conditions are unchanged and not fitted. H2 is absent.

The [CSV](binary-global-v2-results.csv) retains the exact serialized bounds;
the displayed J/mol upper bounds are rounded upward. The supporting-plane
inequality is F>=-0.000001 everywhere. For a candidate endpoint upper value U,
the candidate global optimality gap is at most epsilon+U. The exact reported
gap bounds are close to 0.000001 in Gibbs/RT and all below 0.000001000001.
The tiny endpoint/plane-rounding contribution is retained in the CSV. These
bounds apply to the two candidate states and their convex combinations at
their constructed conserved bulk compositions, including comparison with
arbitrarily many binary phases under the same model. Energy is per mole of
total binary mixture. It is not per mole of H2, a reaction-work result or a
device performance metric. A Gibbs-value gap does not itself bound errors in
composition, phase amount or Henry constant.

The primary capture visits 6,066 cells and leaves 3,036 final cells. The
[exact readback](binary-global-v2-exact-readback.json) passes 3,088 rational
predicates for geometry, saved bounds and candidate-gap arithmetic. In each
case, exact dyadic cell areas sum to the complete x/w rectangle of area 44;
the infinite physical-volume tails are covered separately by analytic bounds.
That authored coordinate area has no probabilistic interpretation.

The [v1 first outcomes](binary-global-v1-findings.md) stay indeterminate and
immutable: each used all 8,191 visits and left 52-55% of its compact domain
unresolved. V2 retains the same tolerance, full domain, per-case visit cap,
depth cap 40, report cap and physical parameters. The changes are documented
in the frozen [deviation](../../../../successors/binary-global-v2/deviation.json).
The v2 report is 856,919 bytes under the original 8,388,608-byte cap. This is an
exploratory successor on already exposed cases and outcomes, with no holdout
or new physical observation. Visited-cell counts describe these algorithms;
they are not a controlled runtime benchmark.

The [derivation](../../../../successors/binary-global-v2/reference.md) adds
monotone minimizing-face reductions and lower entropy curvature valid at the
composition boundaries. It also bounds the quadratic mixing polynomial using
exact rational extrema and uses fair traversal with variation-based splitting.
Analytical derivatives and retained interval AD of the simplified functional
both have to admit each leaf. A separately evaluated alternate scalar identity
is intersected with the AD value enclosure. Both routes share Decimal
arithmetic; independent implementation and derivation review remain useful
trust checks. The [method summary](binary-global-v2-numerical-summary.json)
records which bounds and boundary-convexity branches were actually used.
There are 70 primary and 67 reference leaves using a convex proof on a
composition-boundary cell with composition still active. This records use of
the new boundary argument; it is not an isolated attribution or ablation study.

All 20 T1/T2 development tests pass in existing Python 3.11 and 3.12 runtimes.
They cover exact rational geometry, analytical/AD derivative consistency,
boundary convexity, monotone faces and ideal/attractive fluids with known
global minima. Positive certificate validation and rejected false physical or
incomplete claims are also exercised. A raised plane has a verified negative
point-witness control. The [preseal failure](binary-global-v2-development-failure-01.json)
preserves the initial overly broad alternate-AD fixture result. The algebraic
simplification corrected that bound before freezing; its failing test and
tolerance were retained. No registered fluid case was evaluated before freeze.

The [report and audit replays](binary-global-v2-replay.json) are byte-exact on
Python 3.11 against the original Python 3.12 outputs. All 16 frozen-stage source
and output files preserve SHA-256, byte length and integer-string nanosecond
modification times. The [runtime import check](binary-global-v2-runtime-imports.json)
verifies that both runtimes load the retained arithmetic module by owner path
and raw hash. The [eleven negative payloads](binary-global-v2-forgeries.json)
are rejected with structured errors, including erased cells, numerical/face
trace tampering, domain/tolerance changes, false global/physical promotions and
a forged candidate bound. The null-gap incomplete promotion no longer relies
on the v1 TypeError refusal. The [native verification](binary-global-v2-native-checks.json)
retains 25 tests, 824 replayed attempts, 816 independently accounted pack rows
and 31 prior FND envelopes. One [new envelope and three tamper denials](binary-global-v2-fnd.json)
verify raw integrity and structure only; they do not validate the interval
derivation or physics.

Earlier source-mean PR disagreements remain -57.26% and -45.74% on the zero
interaction card under the explicit PR/IAPWS substitutes. The original vapor
chart and water-pressure reduction, temperature scale, raw repeats, IAPWS
fit-family overlap and independent mixture observations remain unresolved.
The new result bounds a mathematical optimization uncertainty in the retained
model. It does not supply physical accuracy, composition-error bounds,
original experimental processing or calibration. Earlier reacting/ternary
cases, their global stability, kinetics and installed performance are outside
this binary certificate. Other repositories receive no new operating authority.

The [owner verification](binary-global-v2-verification.json) binds source,
outcomes and checks. Storage Guard reports 19.2 GiB free against a 34 GiB
large-operation requirement. Only bounded stdlib computation and existing
read-only runtimes are used. There is no installation, source export,
fresh-installation, branch, commit, push, PR, deployment or physical operation.
