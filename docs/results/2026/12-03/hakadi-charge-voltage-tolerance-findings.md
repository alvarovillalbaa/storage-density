# Hakadi charge voltage crossover at 100 µA

The first admissible caps on the 0.1 mV grid are **4.0706,
4.0374 and 3.9812 V per cell** for 80, 81 and 82 parallel
two-cell strings. Each pair of ten-second windows meets
the fixed TalTech terminal power requirement of 912.733498 W,
rounded, and differs by at most 100 µA in each 2.5-second
mean. The preceding grid tick is excluded for each count.
[Fixed-cap tolerance study](hakadi-charge-quarter-tolerance-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel strings | Last excluded cap (V per cell) | First attained cap (V per cell) | First cap with the power-only screen (V per cell) | Additional voltage with quarter-current tolerance (mV) |
|---:|---:|---:|---:|---:|
| 80 | 4.0705 | 4.0706 | 4.0650 | 5.6 |
| 81 | 4.0373 | 4.0374 | 4.0227 | 14.7 |
| 82 | 3.9811 | 3.9812 | 3.9761 | 5.1 |

The 80-string witness peaks at 4.0706 V and has a largest
quarter difference of 99.328 µA, rounded. Its power
exceeds the requirement by 66.15 µW per string, or about
5.29 mW when scaled to 80 parallel strings. This is the
margin of the attaining pair. The prior 4.0704 V cap
required at least 421.726 µA at 80 strings in the same model.
[Power-only thresholds](hakadi-charge-voltage-ceiling-findings.md) ·
[Exact cap brackets and witness starts](../../../../successors/hakadi-charge-voltage-tolerance-v1/results/study.json)

The search covers 65,839 cap-specific start pieces from
203,746 archive samples. The exact bounds retain 1,649
initial pairs with a possible improvement on the seed
caps. Nineteen subdivisions close the three one-tick
brackets. The audit reconstructs the literal archive and
verifies each witness's peak voltage across the full window.
[Frozen method](../../../../successors/hakadi-charge-voltage-tolerance-v1/README.md) ·
[Verification](hakadi-charge-voltage-tolerance-verification.json)

The caps describe the fixed dispatch under piecewise-linear
interpolation of independently recorded windows. A calibrated
voltage guard band and synchronized recharge availability
along the stock trajectory remain open.
[EN-03 sizing](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-voltage-tolerance-sizing.md)
