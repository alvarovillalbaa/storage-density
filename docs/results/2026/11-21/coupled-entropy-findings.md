# Coupled entropy and spatial variation tighten global-stability bounds

Date: 2026-11-21. Owner: EN-02 storage-density. Portfolio goal: active.

For the unchanged dimensionless regular-solution energy on a free-endpoint
unit interval, all **56 open sufficient upper thresholds** become strictly
smaller. Certified lower estimates of their relative reductions range from
[0.204668, 0.204669]% to [31.464601, 31.464602]%, outward rounded.
These percentages describe upper-bound tightening, not measured performance
or the error in an exact phase boundary.

The [derivation](../../../../successors/coupled-entropy-v1/reference.md)
couples a global quartic entropy remainder to the Neumann mode-complement
gradient cost. This prevents treating the separate entropy and Poincare
inequalities as if they attained equality on the same field. The scalar
maximization yields a sufficient bound for every admissible H1 composition
field. Exact rational quadratic endpoint/vertex and monotone-tail duals
certify it over the entire scalar domain. Scalar lower witnesses certify
only that auxiliary maximum; they are not competing composition fields or
new lower witnesses for the actual critical stiffness.

All 147 parameter views and 1,470 previous state labels remain verbatim.
The earlier critical lower bounds and 91 identified views (87 zero and four
positive) are reused. All 56 new critical intervals retain positive width;
their exact boundaries remain unresolved. Each of the 56 views also has
an explicitly positive dimensionless L2 coercivity certificate at a stiffness
between the new upper and the old sufficient-boundary lower endpoint.

Six source states previously labeled `UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED`
now have a separate uniform unique global-minimum certificate:

| Interaction w | Mean composition | Gradient stiffness b |
| --- | --- | --- |
| 3 | 1/10 and 9/10 | 1/2 |
| 3 | 3/20 and 17/20 | 1 |
| 6 | 1/100 and 99/100 | 2 |

No previously non-global state is promoted. The original labels remain in
the source-state table alongside the new flags.

The [protocol](../../../../successors/coupled-entropy-v1/protocol.json),
[freeze](../../../../successors/coupled-entropy-v1/freeze.json),
[study](../../../../successors/coupled-entropy-v1/results/study.json) and
[audit](../../../../successors/coupled-entropy-v1/results/audit.json) retain
the first complete outcome. The freeze precedes this complete matrix; older
parent outcomes were already exposed, so this is an exploratory extension.
Its independent arithmetic shares source IO, written theory and earlier
proofs; it is not a formal proof assistant or independent physical validation.

Checks and reusable evidence:

- 24 controls on each of Python 3.11 and 3.12; four exact study/audit replays.
  The audit checks 21 entropy constants independently, 56 complete quadratic
  duals, 56 monotone tails, 56 scalar witnesses and all 1,470 old labels.
- 16 whole-report corruptions refused, including a self-consistent false
  upper with recomputed dual coefficients and guards.
- Six derived FND-01 envelopes and 18 hash/producer/unit tamper refusals.
- Five CSVs contain 1,750 rows and 15,827 data cells, all reopened exactly:
  [constants](coupled-entropy-constants.csv), [views](coupled-entropy-views.csv),
  [duals](coupled-entropy-duals.csv), [bands](coupled-entropy-bands.csv), and
  [states](coupled-entropy-states.csv).
- The native pack release retains 25 tests per runtime, 824 scheduled
  pilot/main attempts, 816 independent Decimal main-row balances and 31
  FND-01 records. Its numerical outcomes remain unchanged.

An unused FND receipt-readback branch initially compared the last artifact
file instead of its receipt. Inspection found this before any FND execution.
The [harness correction](coupled-entropy-harness-correction.json) preserves
the original checker and its successful first negative receipt; the single
path correction is followed by new negative/FND captures and readbacks.
Scientific code, inputs, tolerances, freeze and results did not change.

The [analysis](coupled-entropy-analysis.json) and
[owner verification](coupled-entropy-verification.json) bind the outputs;
the [workspace receipt](../../../../../docs/results/2026/11-21/coupled-entropy-verification.json)
preserves the other 23 repository statuses and the earlier evidence chain.
No install, build, source-tree export, publication or recovered-laptop merge
was performed. Fresh export/install remains gated by Storage Guard.

The next scientific gap is a separately registered finite-stiffness
minimizer/phase-boundary study or independently supported material gradient,
length and temperature calibration. These results establish no physical
particle size, kinetics, nucleation barrier, hysteresis, voltage, Wh/kg,
pack improvement, native consumer admission or operating authority.
