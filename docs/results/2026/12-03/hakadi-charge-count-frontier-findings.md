# Minimum counts for matching both halves of a recharge window

The four archived Hakadi recharges reach the TalTech terminal power
floor of 912.733497764 W with the counts below. The sampled windows
have equal integrated current in each half under piecewise-linear
interpolation. The power column is a conservative lower bound over
the windows used to certify continuity.

| Cap per cell (V) | Minimum parallel two-cell strings | Witnessed pair power (W) | Exclusion of the next smaller count |
|---:|---:|---:|---|
| 4.0227 | 82 | 11.143206 | Ten-second upper bound at 81 is too low |
| 4.0650 | 81 | 11.339905 | Ten-second upper bound at 80 is too low |
| 4.0704 | 81 | 11.339905 | Five-second mean-current discrepancy at 80 is strictly positive |
| 4.1000 | 80 | 11.428013 | Unrestricted-by-current upper bound at 79 is too low |

The identical witness at 4.0650 V and 4.0704 V serves the whole
interval. A witness permitted by one cap remains permitted under
any higher cap. The count minimum is therefore 81 throughout
that interval. The 80-string witness used at 4.1000 V stays at or
below 4.0969 V throughout its support.
[Half-window evidence](hakadi-charge-half-window-findings.md) ·
[Mean-current power bounds](hakadi-charge-matched-mean-findings.md) ·
[Unrestricted-current bounds](hakadi-charge-voltage-ceiling-findings.md)

The first three rows reproduce in the independent check of 203,746
original samples and in the isolated replay. The 4.1000 V row combines
the prior verified continuity witness and power exclusion. These
results refer to matched integrated charge over ten seconds in
independently recorded traces. Instantaneous current agreement and
charge availability across the full dispatch trajectory remain open.
[Study](../../../../successors/hakadi-charge-count-frontier-v1/README.md) ·
[Verification](hakadi-charge-count-frontier-verification.json) ·
[Cell archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)
