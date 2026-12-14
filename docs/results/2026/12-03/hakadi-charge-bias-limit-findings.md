# Maximum independent current bias at three Hakadi charge caps

At **4.0400 V per cell**, the largest modeled independent
current-bias radius is **20.696–20.796 µA per cell with 81
strings** and **46.926–47.012 µA with 82**. The second
bound exceeds 2.25 times the first. Both cases retain a
1 W terminal reserve, the full 100 µA quarter-current
difference limit and ±50 µV of separate voltage bias.
[Fixed-bias comparison](hakadi-charge-bias-reserve-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Cap per cell (V) | Maximum independent current-bias radius (µA), bounds rounded outward |
|---:|---:|---:|
| 80 | 4.0760 | 29.256–29.356 |
| 81 | 4.0400 | 20.696–20.796 |
| 82 | 4.0400 | 46.926–47.012 |

For each pair of window starts, the quarter constraint
allows half of its remaining difference budget. The power
constraint allows the surplus at zero current offset
divided by the sum of the mean cell voltages after the
negative voltage offset. The smaller of those quantities
gives the largest allowable current-bias radius for that
pair. The positive voltage offset fixes which starts are
eligible. At all three attaining witnesses, the worst
quarter difference reaches 100 µA while terminal power
still exceeds the reserve requirement.

The search covers 50,961 start pieces with 298 initial
competitive pairs. After 273 subdivisions, each unrounded
bracket is narrower than 0.1 µA. The literal audit
reconstructs the power, current means and both voltage
statistics over each exact witness window.
[Exact bias bounds and witnesses](../../../../successors/hakadi-charge-bias-limit-v1/results/study.json) ·
[Verification](hakadi-charge-bias-limit-verification.json)

These are deterministic limits for independent constant
offsets in the archived windows. Instrument calibration,
dynamic measurement errors and synchronous pack recharge
remain open.
[EN-03 sizing comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-bias-limit-sizing.md)
