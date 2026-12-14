# Exact Hakadi charge matching through 120 strings

The archived recharge windows exclude 120 parallel two-cell
strings at the TalTech terminal requirement of 912.733498 W,
rounded. At this count, two cell windows must meet a summed
mean terminal input power floor of 7.606112481 W, rounded,
while their current means agree in each of four 2.5-second quarters.
The cap of 4.1000 V per cell admits the widest set of windows.
Every stricter voltage cap and every smaller string count
inherits its exclusion.
[Earlier exact exclusions](hakadi-charge-quarter-exact-findings.md) ·
[Hakadi trace archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Per-cell charge cap | Previous necessary strings | New necessary strings |
|---:|---:|---:|
| 4.0227 V | 85 | At least 121 |
| 4.0650 V | 84 | At least 121 |
| 4.0704 V | 84 | At least 121 |
| 4.1000 V | 83 | At least 121 |

The common search domain covers 724,301 start pieces derived
from 203,746 recorded samples. The interval sweep joins
windows from different cells when their current ranges can
overlap in every quarter and their summed power bound reaches
the floor. Exact screening leaves 262 pairs. Each gives a
full-rank system in the two normalized starts and their
squares. None satisfies the start, square, and power conditions
together. All candidate systems close without subdivision.
[Exact results](../../../../successors/hakadi-charge-quarter-frontier-v1/results/study.json)

The audit reconstructs current ranges and power from the
literal source rows and repeats the search from the opposite
end of the fourth quarter's current range. The isolated
replay and audit use the same pinned source files and distinct
Python versions.
[Frozen method](../../../../successors/hakadi-charge-quarter-frontier-v1/README.md) ·
[Verification](hakadi-charge-quarter-frontier-verification.json)

The lower bound concerns exact equality in independently
recorded, piecewise-linear traces. The search ends at 120
strings. A sufficient count, calibrated tolerance for measured
current, and synchronized recharge in a connected pack remain
open.
[EN-03 sizing comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-quarter-frontier-sizing.md)
