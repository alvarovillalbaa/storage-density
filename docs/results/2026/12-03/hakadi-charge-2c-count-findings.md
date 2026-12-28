# First qualifying Hakadi string count after 2C discharge

**83 parallel two-cell strings** are required by the fixed-start
recharge screen at both **4.0400 V** and **4.0760 V** per cell
when each recharge trace follows a 2C discharge. All 82-string
pairs are excluded even at the higher cap. The test retains the
100 µA limit in four fixed quarters and the 1 W reserve above
the 912.733498 W TalTech terminal requirement, rounded here.
[Preceding-discharge screen](hakadi-charge-history-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Tested cap per cell (V) | Power-only lower bound on count | Last excluded | First qualifying | Witness pack power lower bound (W), rounded down | Worst witness quarter gap (µA), rounded up |
|---:|---:|---:|---:|---:|---:|
| 4.0400 | 81 | 82 | 83 | 915.440 | 33.358 |
| 4.0760 | 80 | 82 | 83 | 917.830 | 42.266 |

The 4.0400 V witness reaches a highest bias-adjusted voltage
of exactly **4.03655 V**. It also satisfies every higher cap.
The exclusion of 82 strings at 4.0760 V applies under all
smaller caps. Together these certificates establish the same
83-string minimum at **every cap from 4.03655 to 4.0760 V**,
including both endpoints.

The search used five count probes and two start-pair
subdivisions for the minimum-count witnesses. The 82-string
exclusion came from the initial continuous interval coverage.
The two post-2C traces contribute 99,571 samples. The worst-case
sensor biases remain ±10 µA and ±50 µV per cell. The starts are
fixed within separate records. The count assumes even sharing
of terminal demand, with synchronized pack recharge and
charge availability along the stock trajectory still open.
[Exact count brackets and witnesses](../../../../successors/hakadi-charge-2c-count-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-count-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-count-verification.json) ·
[EN-03 joint resource screen](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-count-sizing.md)
