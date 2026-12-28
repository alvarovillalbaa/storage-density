# Complete screen at a common post-2C charge origin

**Every finite string count is excluded** at caps up to
**4.0760 V per cell** when both Hakadi recharge windows must
begin at equal nominal net charge from the first observed
2C discharge samples. The result also applies at 4.0400 V.
The screen retains the 100 µA limit in four fixed quarters,
the independent static sensor-bias corners, fixed nominal
window starts, and nominal channel alignment.
[Hakadi static-test records](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#static-capacity-tests) ·
[Earlier cycle-origin bounds](hakadi-charge-2c-cycle-origin-findings.md)

The initial power-and-current search excluded counts up
to 128 at both caps. The complete search dropped the
power floor and covered every voltage-eligible start at
4.0760 V. Its nominal current-difference allowance is
80 µA after allocating 20 µA to independent current
offsets. Tighter caps only shrink the start domains.

| Complete screen at 4.0760 V | Count |
|---|---:|
| Voltage-eligible start intervals, cell 1 | 69,942 |
| Voltage-eligible start intervals, cell 2 | 71,338 |
| Paired intervals whose nominal charges overlap | 138,298 |
| Paired intervals surviving the full-window current bound | 9 |
| Paired intervals surviving all four quarter-current bounds | 0 |

Increasing the number of strings changes the power floor
for one two-cell pair. The quarter-current and common-charge
conditions hold at the cell level and the complete cover
already excludes their intersection. The common-charge
coordinate uses the recorded discharge origin and nominal
phase currents. Its equality under other origins or under
uncertainty in the preceding transfer remains open beyond
the earlier 83-string result.
[Bounded count search](../../../../successors/hakadi-charge-2c-aligned-count-v1/results/study.json) ·
[Complete current-domain search](../../../../successors/hakadi-charge-2c-aligned-complete-v1/results/study.json) ·
[Bounded replay](hakadi-charge-2c-aligned-count-verification.json) ·
[Complete replay](hakadi-charge-2c-aligned-complete-verification.json) ·
[EN-03 interpretation](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-aligned-count-sizing.md)
