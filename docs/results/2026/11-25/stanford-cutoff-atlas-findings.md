# Where specific-energy rankings survive cutoff uncertainty

At 5 °C and labeled 1C, the median Panasonic NCR18650B overtakes
the median LG M50 near **3.13 V** when the cutoff is fixed. The
Panasonic median lead is certified over 70.312 mV of the cutoff
range. With independently modeled cutoff offsets of **±10 mV**,
the LG median lead is certified over 379.175 mV and the remaining
120.825 mV are unresolved. The whole groups' energy ranges overlap
throughout the interval at all three offsets.
[Stanford V2 data](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Frozen method](../../../../successors/stanford-cutoff-atlas-v1/README.md)

At 25 °C and labeled 1C, **every measured Panasonic and LG cell
exceeds every measured A123 cell by more than 10% in Wh per listed
kg** at every cutoff from 2.7 to 3.2 V, even with ±25 mV offsets.
At that condition the LG median also exceeds the Panasonic median
throughout the interval. The LG and Panasonic sample ranges
overlap at every cutoff.

| Condition | Panasonic above A123 | LG above A123 | LG above Panasonic |
| --- | ---: | ---: | ---: |
| 5 °C, 1C | 341.541 mV | 500.000 mV | 0 mV |
| 5 °C, 3C | 0 mV | 43.343 mV | 20.344 mV |
| 25 °C, 1C | 500.000 mV | 500.000 mV | 0 mV |
| 25 °C, 3C | 147.759 mV | 237.990 mV | 29.930 mV |

The table gives total nominal-cutoff span with strict all-cell
separation under ±25 mV offsets, including disconnected spans.
At 25 °C and labeled 3C, the LG-over-Panasonic span drops from
117.465 mV at zero offset to 29.930 mV at ±25 mV. The corresponding
overlap covers the rest of the cutoff range. Across all four test
conditions, only LG over A123 has a nonzero common span of strict
all-cell separation. That span shrinks from 52.666 mV at zero
offset to 34.737 mV at ±10 mV and 8.025 mV at ±25 mV. Under
±25 mV the largest contiguous part includes 3.192–3.200 V.
The stronger margin above 10% holds across all four conditions
on 1.546 mV of total cutoff span at ±25 mV.
[Exact endpoints, ties and unresolved spans](../../../../successors/stanford-cutoff-atlas-v1/results/study.json)

The calculation exhausts every cutoff using the recorded first
crossing and near-crossing energy brackets. It retains 333,170
elementary intervals and reconciles the original 216 cutoff rows.
The independent integer verifier reconstructs all 999,546 pairwise
states from the decimal projection.
Cutoff offsets are modeled tolerances. The reported ranges cover
six cells per model in one campaign. Actual cutoff accuracy and
repeatability, independent lots, and pack-level mass and thermal
effects still need measurements.
[Catenaro and Onori data article](https://doi.org/10.1016/j.dib.2021.106894) ·
[Independent verifier](../../../../successors/stanford-cutoff-atlas-v1/verify_integer.py) ·
[Verification](stanford-cutoff-atlas-verification.json)
