# Instantaneous Hakadi current gap after quarter matching

The smallest modeled instantaneous current gap is **at
least 9.156 mA** across the three studied configurations.
Every candidate still has to meet the 1 W terminal reserve
and the 100 µA limit on each 2.5-second mean difference.
The instantaneous comparison aligns the two archived
windows by elapsed time from their starts.
[Current-bias limits](hakadi-charge-bias-limit-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Cap per cell (V) | Minimum worst-case instantaneous gap (mA) |
|---:|---:|---:|
| 80 | 4.0760 | 9.156–9.167 |
| 81 | 4.0400 | 9.799–9.809 |
| 82 | 4.0400 | 9.483–9.491 |

The bounds are rounded outward and include the same
±10 µA independent current bias per cell in every case,
with ±50 µV of voltage bias. The three attaining pairs
have worst-case quarter differences of about 91.46,
99.75 and 99.67 µA, respectively. All three archive
configurations are excluded if the 100 µA limit also
applies to the instantaneous difference.

The peak for a fixed pair is evaluated at the endpoints
and relative sample times of both piecewise-linear
streams. Bounds on current ranges over each pair of
start pieces certify the global result for the screened
domain. From 50,888 start pieces, 786 pairs initially
compete with the seed witnesses. After 723 subdivisions,
every unrounded bracket is within 10 µA. The literal
audit uses a separate merged order for the relative knots.
[Exact intervals and witness times](../../../../successors/hakadi-charge-instantaneous-gap-v1/results/study.json) ·
[Verification](hakadi-charge-instantaneous-gap-verification.json)

The comparison uses separately recorded currents and
declared interpolation. Synchronized measurements of
current and voltage in a connected series pair remain open.
[EN-03 compatibility screen](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-instantaneous-gap-sizing.md)
