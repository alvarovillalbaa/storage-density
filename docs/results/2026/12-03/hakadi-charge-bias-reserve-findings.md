# Hakadi reserve voltage under shared and independent biases

At 81 strings, a **shared ±25 µA current bias** leaves the
1 W reserve cap at **4.0374 V per cell**. Using separate
±25 µA biases moves it to **4.0468 V**, an increase of
9.4 mV per cell. Both cases use ±50 µV of separate voltage
bias per cell, the same TalTech power floor and the same
100 µA limit for each 2.5-second current mean difference.
[Nominal reserve frontier](hakadi-charge-power-headroom-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Nominal first cap (V per cell) | Shared current bias (V per cell) | Independent current biases (V per cell) |
|---:|---:|---:|---:|
| 80 | 4.0753 | 4.0754 | 4.0760 |
| 81 | 4.0374 | 4.0374 | 4.0468 |
| 82 | 3.9964 | 3.9965 | 3.9965 |

Each previous 0.1 mV tick is excluded. The shared offset
cancels in the current difference. Separate offsets can
increase the largest absolute difference by 50 µA, leaving
50 µA of difference for the archived means. Both signals
remain positive even at their lowest offsets, so the two
negative offsets give the minimum mean power. The positive
voltage offset gives the maximum voltage at each cell.

The six searches cover 80,982 start pieces and close all
six one-tick brackets. The audit reconstructs each witness's
minimum power, maximum voltage and worst quarter difference
from the literal archive and the same bias set.
[Exact cap brackets and witnesses](../../../../successors/hakadi-charge-bias-reserve-v1/results/study.json) ·
[Verification](hakadi-charge-bias-reserve-verification.json)

With **independent ±50 µA current biases**, their differential
offset exhausts the whole 100 µA allowance. A robust pair
would require exact equality of the recorded means in every
quarter. The previous exact-equality proof therefore excludes
through 120 strings up to 4.1000 V per cell, even at the
original TalTech power floor before the 1 W reserve.
[Inherited exact-equality exclusion](hakadi-charge-quarter-frontier-findings.md)

The assumed bias radii probe fractions of the recorded
increments. Instrument calibration, time-varying errors
and synchronous recharge in a connected pack remain open.
[EN-03 sizing bands](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-bias-reserve-sizing.md)
