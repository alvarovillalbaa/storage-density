# Hakadi count sensitivity at 100 µA per quarter

Allowing a 100 µA absolute difference in each 2.5-second
mean gives minimum counts of **82, 81, 81 and 80** parallel
two-cell strings at the four TalTech charge caps. These
counts meet the fixed 912.733498 W pack-terminal requirement,
rounded, for their archived ten-second charge windows.
[Hakadi trace archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25) ·
[Exact equality frontier](hakadi-charge-quarter-frontier-findings.md)

| Per-cell charge cap | Power-only lower count | Minimum count at 100 µA | Worst-quarter difference in inherited witness, upper bound (µA) |
|---:|---:|---:|---:|
| 4.0227 V | 81 | 82 | 47.618 |
| 4.0650 V | 80 | 81 | 83.648 |
| 4.0704 V | 80 | 81 | 38.713 |
| 4.1000 V | 80 | 80 | 20.461 |

The four attaining counts reuse prior witnesses whose
quarter discrepancies fall below 100 µA and whose summed
terminal power clears the same requirement. The new scan
considers the three smaller counts between the power-only
limits and these witnesses. It covers 4, 16 and 2,436
power-relevant start pieces, respectively. No pair survives
the exact current-interval and power checks in any of the
three cases. The 4.1000 V case closes with the inherited
witness and the power-only exclusion through 79 strings.
[Power-only brackets](hakadi-charge-voltage-ceiling-findings.md) ·
[Inherited witnesses](hakadi-charge-quarter-window-findings.md) ·
[Exact tolerance results](../../../../successors/hakadi-charge-quarter-tolerance-v1/results/study.json)

## Tolerance required to use one fewer string

The exploratory successor encloses the smallest allowable
worst-quarter difference at all three lower counts. Each
unrounded bracket is narrower than 1 µA. The upper endpoint
comes from a pair of rational window starts with verified
voltage eligibility and mean terminal power.

| Per-cell charge cap | Lower count | Minimum tolerance (µA), bounds rounded outward |
|---:|---:|---:|
| 4.0227 V | 81 | 2,466.480–2,467.363 |
| 4.0650 V | 80 | 3,086.420–3,087.368 |
| 4.0704 V | 80 | 421.726–422.693 |

For 80 strings, increasing the cap from 4.0650 to 4.0704 V
reduces the required tolerance by more than a factor of seven.
The search starts from prior power-qualified windows and
reuses the same archive.
[Critical tolerance results](../../../../successors/hakadi-charge-quarter-tolerance-v1.1/results/study.json) ·
[Critical tolerance verification](hakadi-charge-quarter-critical-tolerance-verification.json)

## Verification and scope

The audit uses literal source rows, exact quadrature and
a reverse fourth-quarter sweep to reproduce the exclusions
and critical tolerance brackets. The 100 µA sensitivity equals one printed
current increment. Instrument calibration and synchronized
pack behavior along the dispatch stock trajectory remain open.
[Verification](hakadi-charge-quarter-tolerance-verification.json) ·
[EN-03 sizing](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-quarter-tolerance-sizing.md)
