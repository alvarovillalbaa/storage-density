# Monotone charge trend: better mean voltage error, persistent failures

The [frozen exploratory successor](../../../../successors/monotone-charge-v1/README.md)
replaces the parent's quadratic incremental-charge trend with eight fixed
monotone pieces. With only B0025 used for fitting, its 100 s RC arm reduces
macro RMSE versus the frozen quadratic RC by **10.927% on B0027** and
**19.189% on B0028**. That meets this successor's exposed-data 10% relative
target. It does not change the original study's NOT_MET outcome or establish
a new independent holdout, physical voltage model or identified OCV/SOC curve.

All four histories were already exposed before the new design. There was no
new knot/tau selection, per-cell refitting, Capacity normalization, temperature
feature or sample removal. Every one of the 112 discharges is scored under all
four models, retaining 448 record-arm rows. B0025 is in-sample; the other cells
are exposed cross-cell comparisons. See the [raw fit](../../../../successors/monotone-charge-v1/results/fit.json),
[comparison](../../../../successors/monotone-charge-v1/results/evaluation.json),
[448-row CSV](monotone-charge-records.csv) and [summary](monotone-charge-summary.json).

## Trend shape and dynamic complexity separate

Equal-record macro voltage RMSE, in mV:

| Source cell | Quadratic Rint | Quadratic RC | Monotone Rint | Monotone RC |
| --- | ---: | ---: | ---: | ---: |
| B0025, fitting | 106.858 | 103.073 | 86.069 | 77.878 |
| B0026, exposed | 104.510 | 103.121 | 94.288 | 103.555 |
| B0027, exposed | 124.653 | 126.041 | 111.793 | 112.268 |
| B0028, exposed | 93.993 | 95.077 | 47.246 | 76.833 |

Monotone Rint improves on matching quadratic Rint in all four cells; its B0028
reduction is 49.734%. Adding the RC branch helps the fitting cell but worsens
all three other cells relative to monotone Rint: about 9.83%, 0.42% and 62.62%
larger RMSE, respectively. Compared with quadratic RC, monotone RC also worsens
B0026 by 0.420%. No winner is selected or retroactively promoted using these
scores. These descriptive contrasts distinguish the tested trend family from
the benefit of the fixed RC branch; they do not identify a physical cause.

Both new fits set the slope of the 1.25–1.50 Ah trend segment to zero. That is
an NNLS boundary outcome under a shared empirical curve, not a measured OCV
plateau. All other training columns are observed. The training charge coordinate
spans about -0.000007332 to 1.900243 Ah; negative initial charge is retained in
the source integration and the declared trend stays zero below zero. Each new
arm flags one B0027 sample outside that fitted range under the 1e-10 Ah guard;
all samples remain scored. This is only a charge-coordinate diagnostic, not
a declaration of physical domain coverage.

## Absolute errors and energy remain separate

All 16 cell/model maximum-voltage diagnostics fail the inherited 150 mV limit.
For monotone RC, maxima are about 1.120, 1.010, 0.357 and 0.642 V in cell order.
Its 50 mV macro RMSE diagnostic also fails in all four cells. Monotone Rint
passes that mean-error diagnostic on B0028 (47.246 mV), but its maximum error
there is still 605.839 mV. A favorable average does not clear the extreme errors.

The monotone RC maximum absolute terminal-energy errors are 0.415%, 1.068%,
4.040% and 2.159%; only the fitting cell passes 1%. Monotone Rint passes energy
in B0025/B0028 and fails B0026/B0027. Terminal energy is integrated using the
same source-sample linear waveform assumption. These energy diagnostics do not
validate physical waveform behavior, thermal response, cell parameters or packs.

The [posthoc maximum locations](monotone-charge-error-locations.json) retain
the source operation/sample, time, current, observed voltage and prediction.
For example, monotone RC's B0025 maximum occurs at source operation 57,
elapsed 3297.953 s, with recorded 3.37194 A and 1.67044 V versus 2.79013 V
predicted. This descriptive localization neither establishes the error's cause
nor justifies trimming low-voltage samples. Every original sample stays included.

## Numerical evidence and remaining scope

The first fit, independent fit audit, evaluation and evaluation audit all pass.
The fitter enumerates 512 Rint and 1,024 RC NNLS faces, with one KKT-admitted
face in each arm. Independent Decimal80 charge/dynamics and unscaled normal
equations check coefficients and objective before evaluation. The full audit
then compares 261,408 nodal predictions and 3,880 metrics across all 448
record-arm rows. Shared source decoding and the written design remain trusted;
the precision comparison is not a formal interval proof or a new experiment.

Fifteen authored T2 numerical controls pass on Python 3.11 and 3.12. Eight exact
phase replays cover both runtimes. The causality checks retain 224 future-voltage
mutations and 224 future-current prefix checks. Five scoped result forgeries
are rejected; four FND-01 envelopes pass and three integrity forgeries are
rejected. A wrong parent-artifact path in post-capture packaging was corrected
after locating the canonical owner artifact; its failed preparation receipt is
preserved and no frozen code or scientific output changed.

The [verification receipt](monotone-charge-verification.json) binds these checks,
native pack/replay results and prior-file preservation. No new measurement,
independent cell/lot validation, source-metrology reconstruction, redistribution
license, physical parameter uncertainty, chemistry ranking or thermal/life/pack
qualification is established. Initial history, aging/temperature dependence,
model identifiability and independent observations remain substantive next gaps.
Storage reserve failure still excludes copied exports and fresh installations.
