# Earlier charge origins for the post-2C Hakadi pair

The measured 2C discharges **increase the charge-coordinate
mismatch** of the 83-string recharge screen. Cell 1 delivered
1.47697 Ah during its measured discharge and cell 2 delivered
1.45777 Ah. The intervening samples bring the nominal
cell-2-minus-cell-1 shift at the recharge start to **+19.20
mAh** when measured from the first observed discharge sample.
Starting at the preceding charge adds a nominal **+11.79 mAh**
to the recharge-only mismatch.
[Hakadi static-test records](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#static-capacity-tests) ·
[Recharge-only bounds](hakadi-charge-2c-progress-findings.md)

| Per-cell cap (V) | Lower mismatch from recharge start (mAh) | From preceding discharge start (mAh) | From preceding charge start (mAh) |
|---:|---:|---:|---:|
| 4.0400 | 132.84 | 151.59 | 143.73 |
| 4.0760 | 128.88 | 147.62 | 139.76 |

Each entry is a lower bound, rounded down, on net charge
in cell 2 relative to cell 1. The earlier-origin columns
include ±10 µA of static current bias and a sensitivity
that permits current of either sign up to 4 A throughout
each step or mode transition. The two records contain
138,174 samples, with gaps of at most 102 ms. The combined
transition durations are 0.404 s from the discharge origins
and 0.808 s from the preceding-charge origins. Within-stage
current is linearly interpolated.

The two earlier origins therefore also exclude equality
of accumulated terminal charge in an unbranched series
path. At 4.0760 V, the residual from the discharge origin
alone corresponds to at least **132.86 s of additional
combined transfer** at the declared 4 A sensitivity
magnitude. This is a charge-equivalent duration. The
physical alignment of the two independently recorded
trajectories and their mapping to deliverable stock remain
open.
[Exact phase integrals and translated bounds](../../../../successors/hakadi-charge-2c-cycle-origin-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-cycle-origin-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-cycle-origin-verification.json) ·
[EN-03 interpretation](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-cycle-origin-sizing.md)
