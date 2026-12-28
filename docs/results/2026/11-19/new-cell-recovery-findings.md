# Frozen voltage models fail the registered new-cell transfer target

The previously registered B0045–B0048 comparison is now executed. All four
source-labeled cells, 288 discharges and 98,076 recorded samples remain. No
model was refitted or selected after acquisition. The 10% RC improvement target
is **not met**. All 48 absolute voltage/energy diagnostic decisions fail.
Passing numerical audits therefore does not validate the voltage models.

Read the [original registration](../../../../successors/new-cell-transfer-v1/registration.json),
[documentary correction](../../../../successors/new-cell-transfer-v1.0.2/README.md),
[analysis](new-cell-recovery-analysis.json), [all record scores](new-cell-recovery-records.csv)
and [verification receipt](new-cell-recovery-verification.json).

## Complete registered outcome

Equal-record macro RMSE first averages each discharge's nonanchor voltage MSE,
then takes the square root. The measured initial voltage is the allowed anchor;
the other voltages score outputs only. Model inputs remain recorded time and
current, with frozen coefficients and a fixed 100 s RC constant. Source Capacity,
temperature, final duration and later voltage do not become fitted features.

The table encloses serialized results outward to 0.001 mV or percentage point.
Positive relative reduction means lower RMSE for monotone RC. Each cell retains
72 discharges and 24,519 samples. The relative target is at least 10% in every
cell, with no postcapture pooling or winner selection.

| Cell | Monotone RC RMSE, mV | Quadratic RC RMSE, mV | Relative RMSE reduction, % |
| --- | --- | --- | --- |
| B0045 | [644.855, 644.856] | [661.517, 661.518] | [2.518, 2.519] |
| B0046 | [500.113, 500.114] | [476.785, 476.786] | [-4.893, -4.892] |
| B0047 | [462.980, 462.981] | [449.587, 449.588] | [-2.980, -2.979] |
| B0048 | [415.166, 415.167] | [403.161, 403.162] | [-2.978, -2.977] |

For example, B0046's monotone RC macro RMSE is 0.50011358889581625 V,
versus 0.47678511982655608 V for quadratic RC. The registered expression
`1 - RMSE_monotone_RC/RMSE_quadratic_RC` is about -4.893%. The monotone trend
therefore increases this error, despite its better results in earlier exposed
cells. B0045's positive 2.519% improvement still falls short of the 10% target.

The two frozen Rint arms also remain in the [16-arm table](new-cell-recovery-scores.csv).
Monotone Rint has lower macro RMSE than monotone RC in all four new cells; this
is a descriptive comparison of fixed arms, not selection of a new validated
model. Every arm/cell fails the 50 mV macro RMSE, 150 mV maximum voltage-error
and 1% maximum relative terminal-energy-error diagnostics. No small error or
observed charge-knot extrapolation count is used to waive those failures.

## Conditions and limits on interpretation

The admitted source README reports 4°C ambient and 1 A constant-current
discharge. B0045/46/47/48 have different declared terminal cutoffs of
2/2.2/2.5/2.7 V. It also reports very low-capacity discharges whose causes were
not fully explained. Every discharge stays in the comparison. The previous
fitting histories used 24°C and pulsed current. This is transfer across source
conditions, not a matched-temperature replication. Temperature, loading,
cutoffs, cell history and other differences are not separately identified.

Zero monotone charge-domain extrapolation samples does not imply interpolation
in temperature, state, chemistry or all input dimensions. A first-voltage
anchor does not identify OCV, SOC, resistance, polarization or aging. Terminal
energy uses the same sample-linear voltage/current reconstruction as the frozen
comparison; sensor uncertainty and the true between-sample waveform remain
uncharacterized. Source Capacity is documented as discharge-to-2.7 V accounting
and is not silently substituted for the full-record energy denominator.

Exact time/voltage fingerprints find no new duplicates against the 112 exposed
prior NASA discharges or among these new cells. That admits the new local
record slots under the registered duplicate rule. It does not authenticate
independent lots, globally untouched histories or physical measurement accuracy.
All 400 old-plus-new record slots are now locally exposed for future work.

## Acquisition, retained refusal and correction

The [NASA PCoE catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
was inspected again. A normal HEAD using `curl -IL` returned the original ETag
and 209,708,670-byte object length. The preceding `curl -ILsS` DNS failure and
earlier rejected escalation remain recorded. No escalation, alternate host,
full archive download or source-group substitution occurred.

Two direct range GETs transferred 14,719,043 bytes: a 256-byte local ZIP header
and the registered compressed member. Both returned HTTP206 with exact ranges,
original If-Match/ETag, total and lengths. DEFLATE termination and CRC match the
registered 14,715,108-byte inner ZIP. The first admission correctly refused its
unsupported documentary name, `README_45_46_47_48.txt`; no MAT numeric fields
had been decoded. The [first refusal](../../../../successors/new-cell-curl-transport-v1.0.1/results/package-admission-refusal.json)
and compressed bytes remain.

Version 1.0.2 freezes the exact documentary member and complete five-member
set before numeric decoding. It preserves the original ZIP bytes, all model
coefficients, thresholds, decoder and scientific kernels. The explicit driver
adapts only the documentary selector in memory and binds the new boundary
version/freeze in every result header. The original pending-stage README and
registration remain historical, unchanged records.

No source was refetched. Both the original compressed range and the inner ZIP
required by the frozen reader remain once, with distinct hashes. The resource
amendment raises final bounded evidence from 24 to 40 MiB before the extra raw
write. The task-owned transfer directory, headers and stderr files were removed;
no extracted MAT files or normalized sample traces are stored on disk.

## Verification and remaining work

The separate frozen Decimal80 kernels check 392,304 predictions and 9,864
metrics across 1,152 record-arm rows. They share the MAT decoder and written
model with the primary path; they are not an independent instrument or physical
experiment. Four exact study/audit replays pass across Python 3.11/3.12.
Fourteen original, 17 transport and seven documentary controls pass per runtime.
Twelve altered complete reports and 36 FND mutations are refused. Eight artifact
and four dataset envelopes bind the raw source and all 288 discharge IDs.

Native verification retains 25 units per runtime, eight pilot and 816 main
attempts, independent Decimal accounting of all 816 main rows, and 31 original
FND envelopes. All previous voltage, chemical, identifiability and other
scientific outcomes remain unchanged. The workspace receipt checks all 24
repository identities and prior file bindings. No commits or publication occur.

NASA catalog acknowledgment is retained, while redistribution rights and sensor
metrology remain unresolved. Dataset manifests consequently use unresolved
rights, no asserted allowed uses and redistribution requiring review. This
local source-based failure is not pack, thermal, lifetime or chemistry-ranking
validation, calibrated uncertainty, hardware qualification or operating authority.
No new laboratory measurements were made. Storage Guard still gates exports,
installation and large allocations; those forms of proof are absent.

The next empirical requirement is compatible, rights-cleared data with known
current/voltage timing, temperature and state/history boundaries before physical
calibration. Any new temperature-dependent or state model needs a new registered
question and separated data; these 400 exposed records cannot become a fresh
confirmatory holdout. Recovered-laptop work remains unmerged. The full research
goal remains active.
