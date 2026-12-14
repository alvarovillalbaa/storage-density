# NASA cell-voltage comparison: relative target not met

The frozen one-RC proxy does not improve voltage reconstruction on either
locally withheld evaluation cell. Relative macro RMSE increases are approximately
1.113% for B0027 and 1.153% for B0028, so the predeclared 10% reduction target
is **NOT_MET**. Both models also fail the separate 50 mV macro RMSE and
150 mV maximum-error diagnostics. These are authored benchmark criteria;
neither passing nor failing them establishes physical qualification.

The [successor](../../../../successors/nasa-voltage-model-v1/README.md) fits all
B0025 discharges and selects tau on the already exposed B0026. The selected
100 s value is the upper edge of the fixed 1/5/20/100 s grid. It reduces
B0026 macro RMSE from about 104.510 to 103.121 mV, a small exposed-selection
gain that does not transfer to the two target cells. No time constant or
capacitance is identified as a physical material parameter.

| Evaluation cell | Model | Macro RMSE (mV), rounded up | Maximum error (mV), rounded up | Maximum record energy error (%), rounded up |
| --- | --- | --- | --- | --- |
| B0027 | rint | 124.653121 | 497.917434 | 4.154747 |
| B0027 | oneRC | 126.040914 | 429.129319 | 3.959391 |
| B0028 | rint | 93.993032 | 596.373137 | 0.694795 |
| B0028 | oneRC | 95.077076 | 592.815957 | 1.009107 |

The RC branch lowers maximum voltage error in both cells while worsening
macro RMSE. Its worst record energy error improves in B0027 and worsens in
B0028. Only Rint B0028 passes the 1% maximum-record energy diagnostic. These
metrics stay separate; no weighted acceptance score conceals a failure.
Table entries round the retained numerical metrics upward, without turning
them into physical uncertainty bounds. The
[full summary](nasa-voltage-numerical-summary.json),
[four model/cell rows](nasa-voltage-cells.csv) and
[112 record rows](nasa-voltage-records.csv) preserve every paired result.

## What the phase gate establishes

The [early design](../../../../successors/nasa-voltage-model-v1/design.json)
predates all new fitting and target-cell decoding. The code/protocol were then
sealed. The [first fitted packet](../../../../successors/nasa-voltage-model-v1/results/fit.json)
and [independent fit audit](../../../../successors/nasa-voltage-model-v1/results/fit-audit.json)
access only B0025/B0026. A separate
[pre-evaluation receipt](nasa-voltage-pre-evaluation-gate.json) records their
hashes with no evaluation claim/result present. The evaluator requires both
external hashes and successful audit before writing its first claim and
decoding B0027/B0028. No target error is used for a second fit or model selection.

The [first evaluation](../../../../successors/nasa-voltage-model-v1/results/evaluation.json)
retains all 28 discharges from each evaluation cell. Complete source voltage/time
hash checks find no cross-cell duplicate across the four source-labeled cells.
This supports the stated local admission rule, without authenticating independent
physical cells, batches or unobserved global/public benchmark exposure. All
four source histories are now decoded in this workflow; future reuse is exposed
research, not a new confirmatory sample.

## Model and numerical scope

Both models use the same initial measured voltage and observed current path,
with a matched quadratic incremental-Ah trend. Rint adds a nonnegative
instantaneous resistance; oneRC adds a nonnegative filtered-current drop.
Later voltage, source Capacity, temperature and cycle-end labels are not model
features. The anchored initial sample is excluded from fitting and scoring.
There is no voltage teacher forcing after initialization. All released source
samples remain in the record, with equal total fitting weight per discharge.

The [derivation](../../../../successors/nasa-voltage-model-v1/reference.md)
distinguishes this current-conditioned reconstruction from prediction under an
unknown load. Incremental charge and zero initial RC state do not establish
true SOC, SOH or initial polarization. Effective trend/resistance coefficients
are not calibrated OCV/material properties. Energy integrates the product of
interpolated nodal voltages and current; neither physical inter-sample waveform
accuracy nor exact continuous RC-model energy is established.

The independent audits pass 83,158 fit checks and 66,517 evaluation checks,
with 147,042 nodal prediction comparisons. Decimal80 pivoted normal equations
and active sets independently check the primary two-pass QR fit. Decimal state
propagation/Simpson metrics check the primary floating paths. Maximum nodal
differences are below 3.212e-15 V in these controls. That numerical agreement
is distinct from the much larger observed benchmark residuals.

Thirty distinct synthetic controls pass on existing Python 3.12.14 and 3.11.16.
Eight [byte-exact phase replays](nasa-voltage-replay.json) and twelve
[full-audit forgery refusals](nasa-voltage-forgeries.json) pass. Two
[FND envelopes](nasa-voltage-fnd.json) and three tamper controls pass on the
existing 3.12 runtime. The [native verifier](nasa-voltage-native-checks.json)
also preserves 25 unit tests, 824 old pilot/main attempts, 816 independent
balances and 31 old envelopes. The
[canonical verification](nasa-voltage-verification.json) binds provenance,
first outcomes and preservation checks.

The failed target remains unchanged. A future investigation of charge-trend,
initial-state, aging or waveform assumptions requires a new registered scope;
it cannot turn tuning on these now-exposed targets into independent confirmation.
Source sensor uncertainty, shared experiment provenance, unknown earlier cell
histories, shared MAT traversal and redistribution rights remain unresolved.
No physical, thermal, lifetime, pack or chemistry-superiority claim follows.
The original intake/chemical negatives and all first outputs are preserved.
Storage Guard reported 17.2 GiB free against 34 GiB required. No new download,
installation, dependency change, current copied source export or fresh-install
proof was performed. No publication, commit, infrastructure action, recovered-
laptop merge or operating authority is implied.
