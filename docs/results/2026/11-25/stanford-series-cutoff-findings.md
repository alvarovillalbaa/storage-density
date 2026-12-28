# Individual and total-voltage cutoffs in reconstructed series strings

At 3.0 V per cell, the 18 V total-voltage rule trips later than the
first-cell rule in all 12 reconstructed six-cell strings. In every
case, at least one individual trace goes below 3.0 V by the time the
total rule trips. The charge delay ranges from 0.00349 to 0.95627 Ah.
The lowest individual voltage in that comparison is 2.591 V. These
strings combine separate laboratory measurements from the Stanford
galvanostatic discharge archive. [Source data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

## Energy at the 3.0 V threshold

At a common extracted charge, the series terminal voltage is the sum of
the six cell voltages. Series work to the first trip integrates that sum
through the earliest individual crossing. Stranded work is the difference
between the six separately usable cell energies and this first-trip
work. The total-voltage rule can accumulate additional work after a cell
has gone below the comparison threshold.

| Cell model label | Chamber °C | Labeled rate | First-cell work (Wh) | Stranded (Wh) | Stranded (%) | Delay (Ah) | Lowest cell through total trip (V) |
|---|---:|---:|---:|---:|---:|---:|---:|
| LFP | 5 | 1C | 16.698 | 8.147 | 32.79 | 0.55192 | 2.916 |
| LFP | 5 | 3C | 0.000 | 9.978 | 100.00 | 0.00349 | 2.781 |
| LFP | 25 | 1C | 23.307 | 13.405 | 36.51 | 0.87044 | 2.865 |
| LFP | 25 | 3C | 0.117 | 19.451 | 99.40 | 0.95627 | 2.849 |
| NCA | 5 | 1C | 26.042 | 16.402 | 38.64 | 0.87683 | 2.641 |
| NCA | 5 | 3C | 0.000 | 6.021 | 100.00 | 0.10237 | 2.591 |
| NCA | 25 | 1C | 56.686 | 1.932 | 3.30 | 0.10593 | 2.935 |
| NCA | 25 | 3C | 21.358 | 2.991 | 12.28 | 0.16247 | 2.946 |
| NMC | 5 | 1C | 59.283 | 12.546 | 17.47 | 0.74682 | 2.831 |
| NMC | 5 | 3C | 13.687 | 5.144 | 27.32 | 0.26843 | 2.909 |
| NMC | 25 | 1C | 84.495 | 4.279 | 4.82 | 0.25571 | 2.895 |
| NMC | 25 | 3C | 36.551 | 10.961 | 23.07 | 0.57088 | 2.897 |

For NCA at 5 °C and labeled 1C, the first cell trips after 1.244 Ah
while the string average is still 3.308 V. The total rule trips at
2.121 Ah, after adding 16.626 Wh, with one cell reaching 2.641 V.
For LFP and NCA at 5 °C and labeled 3C, the first-cell rule starts
at zero usable charge because one or more initial samples are already
at or below 3.0 V.

## Cutoff sensitivity and scope

At 2.7 V per cell, all 12 strings show a positive delay and a
below-threshold cell. The two cold NCA strings end before the modeled
16.2 V total trip, giving observed delay lower bounds of 0.282 Ah at
labeled 1C and 0.702 Ah at labeled 3C. At 3.2 V, ten strings show a
positive delay and below-threshold voltage. The cold LFP and NCA
strings at labeled 3C trip immediately under both rules.

The four conditions reuse the same model cohorts. The ratio of the
highest to lowest median logged current within a cohort reaches 1.0467
for NCA at 25 °C and labeled 3C. Equal extracted charge therefore
aligns the measured curves structurally while leaving current-history
differences in their voltages. Coupling, balancing, transient loads
and installation losses are outside the reconstruction. A connected
string with synchronized cell voltage, shared current and temperature
measurements would test whether the modeled delays recur.

An independent reconstruction from 154,170 raw rows checks all 36
series cases and 216 standalone cell endpoints. The first audit
stopped at a workbook-label mismatch. Audit v1.0.1 corrected the ID
mapping and reproduced the retained scientific capture.
[Protocol](../../../../successors/stanford-series-cutoff-v1/protocol.json) ·
[Audit deviation and replay command](../../../../successors/stanford-series-cutoff-v1/audit-deviation-v1.0.1.md) ·
[Full results](../../../../successors/stanford-series-cutoff-v1/results/study.json) ·
[Verification](stanford-series-cutoff-verification.json)
