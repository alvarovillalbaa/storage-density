# Minimum opening-charge allowance at fixed Hakadi timing radii

At **4.0760 V per cell**, the minimum allowance on the **0.001 mAh grid**
is **148.753 mAh** for **±15.7 ms** of independent start error per trace.
The immediately lower allowance, 148.752 mAh, is excluded over all continuous
window starts. At the next tested radius, **±15.8 ms**, the minimum rises to
**152.381 mAh**, an increase of **3.628 mAh** between the two grid cases.
The same values hold with and without the full 1 W terminal reserve.

| Cap per cell (V) | Timing radius per trace (ms) | Last excluded allowance (mAh) | First attained allowance (mAh) |
| ---: | ---: | ---: | ---: |
| 4.0600 | 1.1 | 147.636 | 147.637 |
| 4.0760 | 0.0 | 147.634 | 147.635 |
| 4.0760 | 1.8 | 147.637 | 147.638 |
| 4.0760 | 5.0 | 148.729 | 148.730 |
| 4.0760 | 10.0 | 148.740 | 148.741 |
| 4.0760 | 15.7 | 148.752 | 148.753 |
| 4.0760 | 15.8 | 152.380 | 152.381 |
| 4.0760 | 25.8 | 152.530 | 152.531 |

Each witness uses one fixed opening-charge correction for all pairs of
allowed shifts in the two 10 s windows. At ±15.7 ms the unrounded correction
is about 148.752742950 mAh. The witness at ±15.8 ms uses a second-cell window
about 9.485 s later in the same trace. Both witnesses meet the full reserve,
with certified worst mean pack terminal powers of at least 922.2671 and
922.8672 W, respectively. The two timing radii are adjacent on the previous
0.1 ms timing grid. The allowance threshold inside that 0.1 ms interval
remains open.

All 16 voltage, radius and power cases have adjacent allowance bounds.
Reusing each base-power exclusion and its reserve-qualified witness closes
the corresponding power interval. The literal audit reopens 99,571 samples,
recomputes the waveform and charge bounds, and reproduces all 16 results.
These are model bounds for the same two archive traces. The actual opening
charge alignment, timing errors and series recharge behavior still require
physical measurements.

[Method](../../../../successors/hakadi-charge-2c-jitter-allowance-v1/README.md) ·
[Frozen results](../../../../successors/hakadi-charge-2c-jitter-allowance-v1/results/study.json) ·
[Verification](hakadi-charge-2c-jitter-allowance-verification.json) ·
[Dispatch comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-jitter-allowance-findings.md)
