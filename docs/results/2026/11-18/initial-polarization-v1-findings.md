# Initial-state conditioning mostly worsens the frozen RC proxy

Estimating the anchored initial-state scalar from early voltage worsens matched
late-suffix macro RMSE in 10 of the 12 cell/cutoff comparisons. Only B0028 with
100 or 300 s prefixes improves, by approximately 2.45% and 2.61%. The original
V0-only model's failed voltage target remains unchanged. These new forecasts
use additional voltage observations and are not a repeat of that earlier test.

The separate suffix oracle, allowed to fit one unrestricted scalar per record
using all future scored voltages, still leaves macro RMSE of approximately
94–119 mV. Within this fixed global model and initial-state scalar family,
initial-state adjustment cannot remove the orthogonal reported-voltage residual.
This is an exposed-data approximation limit, not identification of the physical
cause, a confidence interval or evidence about a new cell population.

Read the [registered successor](../../../../successors/initial-polarization-v1/README.md),
[derivation](../../../../successors/initial-polarization-v1/reference.md),
[protocol](../../../../successors/initial-polarization-v1/protocol.json),
[first result](../../../../successors/initial-polarization-v1/results/study.json)
and [verification](initial-polarization-v1-verification.json).

## Matched late-voltage results

All rows score the identical original samples after 300 elapsed seconds. The
three fits use only original nonanchor observations through 30, 100 or 300 s,
respectively. Every cell contributes all 28 discharge records. The global
coefficients and tau=100 s remain the parent's frozen values. No cutoff is
selected from these results. Values below are macro RMSE in mV, rounded to
three decimals; they are not error or uncertainty bounds.

| Source cell | Rint | Zero-state RC | Prefix state, 30 s | Prefix state, 100 s | Prefix state, 300 s | Future-label oracle |
|---|---:|---:|---:|---:|---:|---:|
| B0025 | 108.419 | 105.434 | 140.360 | 111.213 | 108.037 | 103.740 |
| B0026 | 105.870 | 105.410 | 169.401 | 115.766 | 110.649 | 100.722 |
| B0027 | 119.902 | 123.441 | 948.463 | 264.124 | 181.274 | 119.234 |
| B0028 | 95.941 | 97.324 | 111.515 | 94.938 | 94.788 | 94.449 |

A generic constant forecast bias is fit using exactly the same prefix and one
scalar. It is an information-matched comparator without an initial-state
interpretation. Its macro RMSE values are:

| Source cell | Bias, 30 s | Bias, 100 s | Bias, 300 s |
|---|---:|---:|---:|
| B0025 | 105.387 | 105.883 | 106.517 |
| B0026 | 105.965 | 106.872 | 108.129 |
| B0027 | 146.707 | 147.804 | 154.171 |
| B0028 | 95.589 | 95.340 | 95.096 |

Neither form supplies a consistent four-cell improvement. The much larger
B0027 initial-state errors remain present rather than being clipped, excluded
or replaced by a more favorable record. The
[336-row CSV](initial-polarization-records.csv) and
[complete cell/cutoff summary](initial-polarization-summary.json) preserve all
five scored arms and the signed per-record estimates. Cutoffs and discharges
overlap; they are not independent statistical replicates.

## Why the initial anchor matters

With signed initial drop p0, retaining the measured V0 requires shifting the
inferred source level as well. The resulting path is

```
V(t;p0) = V_zero(t) + p0*(1-exp(-t/tau)).
```

An initial terminal voltage alone cannot separate source level and polarization.
The scalar can be fitted algebraically only after fixing the other empirical
trend/resistance parameters and admitting later voltage observations. Every
fitted scalar in this study is negative; the 30 s estimates have rounded extrema
of about -1.177 to -0.052 V. These values absorb residuals conditional on that
model. They are not measured initial polarization, recovered charge history or
physically calibrated OCV/SOC estimates.

For bounded additive prefix residual perturbations, the derived scalar
L-infinity amplification is sum(g)/sum(g^2), g=1-exp(-t/tau). It is at least
1/(1-exp(-T/tau)), approximately 3.8583 at 30 s. No sensor-error magnitude is
assumed. In the actual reused records the maximum-suffix prediction factors
range approximately 4.930–6.675, 2.113–2.274 and 1.276–1.289 for the three
cutoffs. These are rounded sensitivity extrema, not calibrated uncertainty.
Model-form error can also enter the fitted scalar and is not bounded by this
additive-perturbation calculation.

## What the oracle establishes

The oracle minimizes squared suffix error in the fixed span of the gain vector,
with a separate unrestricted scalar for every record. Its exact real-arithmetic
SSE formula is sum(r^2)-sum(g*r)^2/sum(g^2). The surviving residual is orthogonal
to that vector. No prefix-only choice of that same scalar can beat the suffix
optimum on those samples; imposing additional scalar constraints cannot lower
the unrestricted optimum. This does not cover refitting the global trend,
resistance or time constant, adding model states, or changing measured inputs.

For context, all four computed oracle floors exceed the parent's authored
50 mV diagnostic when that number is applied to this common suffix. This is a
descriptive benchmark comparison, not a newly preregistered acceptance gate or
a retest of the original full-record hypothesis. The oracle intentionally uses
future labels and cannot be reported as attainable forecasting performance.
The analytic projection result and independent high-precision calculation are
the evidence; no formal interval-library certificate or physical-error bound
is claimed. The positive residual does not identify which model, source or
sensor mechanism produced it.

## Information boundary and verification

The first new capture followed a freeze of 10 local files and 85 producer/lineage
bindings. Seventeen T2 authored controls pass on existing Python 3.12.14 and
3.11.16, covering anchor preservation, signed projections, fixed scoring windows,
future-prefix rejection and deterministic perturbation amplification. The
[development record](../../../../successors/initial-polarization-v1/development.json)
retains preseal comparison-count and documentation-patch corrections. No
scientific capture or audit failed, and no postfreeze source correction occurs.

The [Decimal70 audit](../../../../successors/initial-polarization-v1/results/independent.json)
independently propagates forced states, fits projections and computes complete
suffix metrics: 9,744 record-field plus 156 summary comparisons, 672 oracle
inequality checks and 112 common-suffix identity checks. Source MATLAB traversal
and the written model are shared trusted components. Mixed-unit discrepancy
summaries are numerical diagnostics, not voltage or physical error estimates.

All four [exact-byte replays](initial-polarization-replays.json) pass across the
two interpreters. The [source-record causality controls](initial-polarization-causality.json)
alter future voltages in all 336 record/cutoff cases: fitted prefix parameters,
current/V0-only paths and suffix forecast vectors remain bit-identical, while
the intentionally future-dependent oracle changes. This establishes the stated
algorithmic boundary under a known complete current path, not prediction of an
unknown load or independent whole-cell validation.

Five scoped [forgeries](initial-polarization-forgeries.json) are rejected for
the scalar, prefix count, score boundary, oracle MSE and duplicate identity.
Two [FND envelopes](initial-polarization-fnd.json) and three integrity controls
pass; generic schema acceptance establishes no physical semantics. The
[native verifier](initial-polarization-native-checks.json) preserves 25 tests,
824 pilot/main attempts, 816 independent balances and 31 old FND envelopes.

All four histories were exposed before this study. Chronological within-record
separation does not replace held-out independent cells/lots, source metrology,
authentic earlier history, rights, temperature/aging characterization or physical
model validation. The original voltage failure, continuous-energy result,
chemical negatives and first bytes remain unchanged. Storage Guard reports
13.4 GiB free against 34 GiB required. No new download, installation, copied
source export, fresh-install proof, publication, infrastructure, recovered-laptop
merge, physical experiment or operating authority is created.
