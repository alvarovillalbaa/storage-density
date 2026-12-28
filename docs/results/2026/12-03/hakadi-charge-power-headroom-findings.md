# Maximum Hakadi charging margin near the voltage crossover

The maximum archive margin for 80 strings at **4.0706 V per
cell is 25.154–25.884 mW** above the fixed TalTech terminal
requirement. Adding 1 mV per cell leaves the same bounds.
For each of the three string counts, the increase in the
maximum margin over this 1 mV step is less than 1 mW.
The same 100 µA limit applies to every 2.5-second current mean.
[Voltage crossover](hakadi-charge-voltage-tolerance-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | First cap (V per cell) | Cap with 1 mV added (V per cell) | Maximum pack-terminal power margin at either cap (W), bounds rounded outward |
|---:|---:|---:|---:|
| 80 | 4.0706 | 4.0716 | 0.025154–0.025884 |
| 81 | 4.0374 | 4.0384 | 1.982253–1.983030 |
| 82 | 3.9812 | 3.9822 | 0.111068–0.112043 |

Across six cases, the search covers 17,368 start pieces and
keeps 44 pairs after screening with exact power and quarter
current intervals. Seventy subdivisions enclose all six
maxima within 1 mW at the pack terminals. Rational window
starts attain every lower bound.
[Exact results](../../../../successors/hakadi-charge-power-headroom-v1/results/study.json) ·
[Verification](hakadi-charge-power-headroom-verification.json)

## Voltage crossover for a 1 W reserve

The first caps on the 0.1 mV grid that support a 1 W modeled
reserve are 4.0753, 4.0374 and 3.9964 V per cell. The
preceding grid tick is excluded for each count.

| Parallel strings | Last excluded cap (V per cell) | First cap with 1 W of headroom (V per cell) | Increase from the original crossover (mV) |
|---:|---:|---:|---:|
| 80 | 4.0752 | 4.0753 | 4.7 |
| 81 | 4.0373 | 4.0374 | 0.0 |
| 82 | 3.9963 | 3.9964 | 15.2 |

The initial reserve attempt stopped at its 80-string seed,
which supplied only 0.764 W of margin. The corrected search
bounds the archive maximum at the registered upper cap of
4.1000 V per cell at **4.396290–4.397286 W**, rounded
outward. A qualifying rational pair from that search
seeds the crossover calculation. The attained margin at
4.0753 V is about 1.405 W for the selected pair.
[Retained first attempt](../../../../successors/hakadi-charge-power-headroom-v1.1/results/failure.json) ·
[Corrected cap brackets](../../../../successors/hakadi-charge-power-headroom-v1.2/results/study.json) ·
[Reserve verification](hakadi-charge-power-reserve-verification.json)

These are ten-second power margins in the interpolated
archive at the same fixed TalTech dispatch. An operating
margin with calibrated measurements and pack recharge along
the stock trajectory remain open.
[EN-03 sizing](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-power-headroom-sizing.md)
