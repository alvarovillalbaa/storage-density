# GITT voltage-slope pooling across rest durations

The five rest-duration records from one 1 Ah NMC811/graphite
cell admit a common root-time voltage slope in **55 of 63**
grouped comparisons without a peak voltage-decline cap.
With a separately fitted cap for each record, all **63**
exclude a common slope. Allowing a larger cap learned from
other files admits a common slope in **43**. The comparison
uses matching pulse ordinals, a shared residual allowance,
and separately adjustable voltage offsets and history
weights for each file.
[Measured dataset](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Earlier cap transfer](../11-25/gitt-rate-transfer-findings.md)

| Peak decline cap | Common slope compatible | Joint exclusion even though every file fits on its own | Source exclusion before pooling |
| --- | ---: | ---: | ---: |
| Fitted to each window | 0 | 63 | 0 |
| Transferred from other files | 43 | 7 | 13 |
| Removed | 55 | 8 | 0 |

All 73 prior voltage decisions enter the grouping. Twenty-one
ordinal and residual-budget groups have at least two files,
with three history families each. Five groups have one file
and remain outside the pooling counts. At the primary 0.5 mV
residual allowance, the corresponding common-slope counts
are 0, 26 and 29 of 36.

## How closely does the ordinal match align charge?

The current integration checks 176,320 rows and all 190 pulse
starts. Across all five records, the upper bound on relative
discharged-charge spread is within **12.5 mAh** at 22 of 38
pulse ordinals. The other 16 brackets cross 12.5 mAh. This
threshold is half the nominal 25 mAh pulse step. The bound
assumes current stays between adjacent readings between those
readings, and starts at each file's first sample.

All eight uncapped common-slope exclusions occur in groups
where the charge-spread bound crosses 12.5 mAh. All 24
uncapped comparisons whose group passes the charge check
admit a common slope. Locally fitted caps exclude a common
slope in those same 24 comparisons. This difference persists
among the groups that align best by relative discharged charge.
The files' initial states of charge remain unobserved.

## Example at 0.5 mV residual

Allow each record its own ratio of prior-pulse amplitude to
target-pulse slope between zero and two. The common slope
interval across all five records is about **7,706–7,827
µV/√s** at pulse 29 and **6,487–7,212 µV/√s** at pulse 30
without the decline cap. With transferred caps, the pulse
30 interval narrows to about **7,059–7,212 µV/√s**.

Under the zero-history model without a cap, pulses 29 and
30 both exclude a common slope. The minimum spreads are
113.057 and 260.168 µV/√s, respectively. A nondecreasing
slope across rest labels fits pulse 29. A nonincreasing
slope fits pulse 30. Their allowed charge spreads extend
to 16.131 and 16.697 mAh. This comparison leaves a common
direction of rest-duration dependence unresolved.

The audit re-decodes the binary-rational current tape,
verifies pulse boundaries independently and checks exact
range and monotonicity certificates on the directed
projections. The inputs describe one exposed full-cell
recording campaign. A common root-time voltage slope
leaves electrode diffusion, absolute state alignment and
temperature effects unresolved.
[Method](../../../../successors/gitt-rest-pooling-v1/README.md) ·
[Exact results](../../../../successors/gitt-rest-pooling-v1/results/study.json) ·
[Verification](gitt-rest-pooling-verification.json)
