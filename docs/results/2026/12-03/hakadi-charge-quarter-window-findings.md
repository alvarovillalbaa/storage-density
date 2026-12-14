# Quarter-window current differences in Hakadi recharge traces

The four previously minimal string counts for matching both
five-second halves cannot also match all four 2.5-second means.
Each interval below encloses the smallest possible worst-quarter
current difference, with exact agreement in both halves and
the same TalTech power floor. Both cells stay within the
stated voltage cap throughout their respective ten-second windows.
[Half-window frontier](hakadi-charge-count-frontier-findings.md) ·
[Hakadi cell archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Per-cell cap | Parallel two-cell strings tested | Minimum worst-quarter difference (µA), bounds rounded outward |
|---:|---:|---:|
| 4.0227 V | 82 | 47.459–47.618 |
| 4.0650 V | 81 | 83.453–83.648 |
| 4.0704 V | 81 | 38.523–38.713 |
| 4.1000 V | 80 | 20.348–20.461 |

The scan evaluates 427,103 start-piece pairs with overlapping
full-window current ranges and sufficient upper power. It
eliminates pairs whose interval values cannot give equal
five-second charge, then refines 235 competitive pairs.
Continuity witnesses attain the corresponding upper bounds
while matching both halves exactly. At 4.1000 V the first
quarter in the attaining witness is about 20.44 µA lower
in the first cell, and the second is about 20.44 µA higher.
Their differences cancel in the half-window mean.
[Exact intervals and witness times](../../../../successors/hakadi-charge-quarter-window-v1/results/study.json)

The discrepancies are smaller than the archive's 100 µA
display increment. They give a geometric exclusion for the
piecewise-linear traces at the tested counts. Calibrated
measurement uncertainty, synchronized series current and
recharge throughout the pack trajectory remain open.
[Frozen method](../../../../successors/hakadi-charge-quarter-window-v1/README.md) ·
[Verification](hakadi-charge-quarter-window-verification.json)
