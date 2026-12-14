# Delivered cell energy at common terminal-voltage cutoffs

On 72 published discharges of 18 commercial cells, raising the comparison
threshold from 2.7 to 3.2 V reduced the A123 LFP model's median specific energy
by 98.3–100% across the four tested temperature and rate combinations. At
5 °C and labeled 1C, the Panasonic and LG median order reversed between
3.0 and 3.2 V. Their sample ranges overlapped at both voltages. At 25 °C and
labeled 3C, all three model pairs separated at 2.7 V and all three overlapped
at 3.0 V, including the uncertainty from stopping inside the crossing
interval. [Frozen method](../../../../successors/stanford-discharge-energy-v1/README.md)

| Chamber target | Rate label | Cutoff (V) | Panasonic NCA | LG NMC | A123 LFP | Pairs separated out of 3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 5 °C | 1C | 2.7 | 179.02 | 198.52 | 78.33 | 2 |
| 5 °C | 1C | 3.0 | 155.85 | 166.94 | 55.24 | 2 |
| 5 °C | 1C | 3.2 | 122.54 | 119.32 | 0.013 | 2 |
| 5 °C | 3C | 2.7 | 61.49 | 110.88 | 57.60 | 1 |
| 5 °C | 3C | 3.0 | 22.20 | 46.70 | 0.00 | 0 |
| 5 °C | 3C | 3.2 | 0.60 | 12.82 | 0.00 | 1 |
| 25 °C | 1C | 2.7 | 220.26 | 232.94 | 97.47 | 2 |
| 25 °C | 1C | 3.0 | 205.45 | 219.03 | 83.80 | 2 |
| 25 °C | 1C | 3.2 | 180.73 | 193.71 | 1.62 | 2 |
| 25 °C | 3C | 2.7 | 130.62 | 188.84 | 86.94 | 3 |
| 25 °C | 3C | 3.0 | 82.05 | 124.82 | 38.67 | 0 |
| 25 °C | 3C | 3.2 | 46.23 | 75.21 | 0.84 | 2 |

Model entries are medians in Wh per kg of published listed cell mass, six
cells per model. Pair separation compares the lowest left-bracket energy
with the highest right-bracket energy across the two groups. It held in 19
of 36 comparisons. At 5 °C and labeled 1C, for instance, the stop-bracket
ranges at 3.2 V were 42.24–148.48 Wh/kg for Panasonic and 98.41–177.33 Wh/kg
for LG. [First result](stanford-discharge-energy-first.json)

All 216 run/threshold combinations met the frozen ranking eligibility checks.
There were 197 bracketed crossings and 19 cases already at or below the given
threshold when their observed discharge window began. The latter contribute
zero energy in that window. The longest gap between step-5 samples was
1.0018 seconds. Mean applied currents differed slightly from the capacity-based
interpretation of the labels. At 25 °C and labeled 1C, Panasonic ran at about
3.20 A (0.96C relative to 3.35 Ah) and LG at 5.00 A (1.03C relative to 4.85 Ah).
The calculation uses the logged current at each sample.

The results apply to these cell models and chamber conditions. The common
voltage limits represent a diagnostic service requirement. Cell design,
charge procedure, nominal-rate conventions and chemistry vary by model.
Wh/kg uses one published mass per product and excludes pack overhead.
The sample and stop ranges leave population variability, instrument accuracy
and energy preceding the first logged discharge sample unquantified.
[Stanford data article](https://doi.org/10.1016/j.dib.2021.106894) ·
[Published data and license](https://doi.org/10.17632/kxsbr4x3j2.2)

The independent Simpson integration reproduced all 216 stop-energy rows and
the 12 comparison groups. Its largest energy difference was
7.11 × 10⁻¹⁴ Wh and largest stop-time difference was 4.55 × 10⁻¹³ s.
[Numerical audit](stanford-discharge-energy-audit.json) ·
[Verification](stanford-discharge-energy-verification.json)
