# Initial charge alignment changes the GITT pooling result

Across 39 selected windows from five rest-duration records
of one NMC811/graphite cell, the flexible history model
without a voltage-decline cap fits a common charge-indexed
slope curve with **5.047 mAh** of starting-charge spread.
It uses the same maximum slope variation needed within
individual files. With locally fitted decline caps, the same
history family requires **219.611 mAh** at its own within-file
reference under linearly interpolated current. Even the
pairwise lower bound that allows uncertain intersample current
is about **19.618 mAh**, above the 12.5 mAh half-step.
[Published measurements](https://data.mendeley.com/datasets/98thdkgp8z) ·
[Previous pulse-ordinal pooling](gitt-rest-pooling-findings.md)

Each file has one offset shared by all of its pulses. The
reference is the largest minimum slope variation across the
five individual fits, in µV/√s per mAh. The rates and spans
below are rounded from rational bounds. The last two columns
give the exact inverse result at a maximum offset span of
12.5 mAh, expressed in multiples of each row's reference.

| Decline cap | History family | Reference rate | Trapezoidal offset span at reference (mAh) | Required rate multiple with trapezoidal current | Lower bound with intersample uncertainty |
| --- | --- | ---: | ---: | ---: | ---: |
| Removed | Zero | 25.505 | 15.250 | 1.1607 | 0.9890 |
| Removed | Equal | 24.535 | 46.424 | 3.7124 | 1.6721 |
| Removed | Flexible ratio 0–2 | 20.315 | 5.047 | 1.0000 | 0.9890 |
| Local | Zero | 30.477 | 219.611 | 3.1443 | 1.1834 |
| Local | Equal | 31.022 | 207.777 | 3.5522 | 1.5999 |
| Local | Flexible ratio 0–2 | 30.477 | 219.611 | 3.1443 | 1.1834 |

At the reference rate, a 12.5 mAh span is compatible in
one of the six combinations under trapezoidal current. Four
are excluded even by the intersample lower bound. The
uncapped zero-history case remains unresolved when current
is allowed to vary between readings. At four times the
reference, all six have a trapezoidal witness within 12.5 mAh.
The maximum width of the directed trapezoidal rate
enclosures at that offset span is below
6 × 10⁻¹² µV/√s per mAh.
[Exact offset spans](../../../../successors/gitt-charge-offset-v1/results/study.json) ·
[Exact inverse rates](../../../../successors/gitt-charge-offset-v1/half-step-rate-v1/results/study.json)

The results use a relative charge origin for each file and a
benchmark reference derived from the same exposed voltage
windows. The broad-current calculation gives necessary pair
separations and leaves simultaneous current-path feasibility
open. A constructive fit is conditional on the measured
records and chosen model. Actual initial charge, physical
voltage-slope smoothness, causal rest effects and electrode
diffusion remain unresolved.
[Method](../../../../successors/gitt-charge-offset-v1/README.md) ·
[Verification](gitt-charge-offset-verification.json)
