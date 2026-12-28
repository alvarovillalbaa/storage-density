# Transferring GITT decline-rate limits across records

A rate cap learned from the other rest-duration records admits **206 of
219** held-out fits. It excludes **13**. All 206 compatible slope ranges
are wider than when the cap is fitted to each window. Only 100 retain a
certified narrower range than the uncapped model.
[Protocol](../../../../successors/gitt-rate-transfer-v1/protocol.json) ·
[Measured cell data](https://data.mendeley.com/datasets/98thdkgp8z/1)

## Method

The data cover five rest-duration records from one 1 Ah NMC811/graphite
pouch cell. Each of the 73 earlier decisions remains in the comparison.
Within each residual allowance and history family, the maximum certified
upper peak rate from the other records sets the cap. This rule guarantees
admission of the corresponding training windows. The target slope,
history weight and voltage offsets can adapt to the held-out measurements.

| Rest duration of held-out record (min) | Compatible fits | Exclusions |
| --- | ---: | ---: |
| 4 | 12 | 0 |
| 8 | 36 | 0 |
| 10 | 45 | 0 |
| 16 | 46 | 11 |
| 32 | 67 | 2 |

## Slope resolution at a 0.5 mV residual

The medians compare the same 38 compatible decisions in each history
family under the transferred cap and under the original per-window cap.
The reported widths are the widths between attainable endpoints.

| Prior-pulse amplitude relative to the target | Compatible | Fitted-cap median width (µV/√s) | Transferred-cap median width (µV/√s) |
| --- | ---: | ---: | ---: |
| Zero | 38 of 39 | 2.393 | 455.081 |
| Equal | 38 of 39 | 1.436 | 432.862 |
| Common ratio from zero to two | 38 of 39 | 2.393 | 801.963 |

The median transferred-to-uncapped width ratio in the third family
is 93.3%. The directed endpoint bounds give the same ratio to this
precision. A cap that admits most target windows therefore leaves
most of the uncapped slope ambiguity in this comparison.

## Verification and scope

The audit independently reconstructs all 60 training caps, all 13
exclusions and 412 slope endpoints. It checks 29,664 sample
constraints. The earlier minimum-rate brackets separately agree with
all transfer classifications.

The 73 decisions and the underlying voltages were exposed in earlier
studies. The held-out split applies to selection of the cap. The results
measure compatibility under these midpoint-clock, history and residual
assumptions for this cell. Physical diffusivity, transfer to an independent
specimen and pack calibration remain open.

[Exact study](../../../../successors/gitt-rate-transfer-v1/results/study.json) ·
[Independent audit](../../../../successors/gitt-rate-transfer-v1/results/audit.json) ·
[Verification](gitt-rate-transfer-verification.json)
