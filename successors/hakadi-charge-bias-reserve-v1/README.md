# Hakadi reserve with bounded additive measurement biases

The [nominal headroom study](../hakadi-charge-power-headroom-v1.2/README.md)
found the first cap for a 1 W terminal reserve. This
successor holds the dispatch and 100 µA quarter-current
limit fixed and varies the interpretation of a ±25 µA
current bias. Each cell has a separate ±50 µV voltage
bias in both cases.

The shared current bias shifts both means equally.
Independent current biases can add 50 µA to their
absolute discrepancy, leaving a 50 µA difference budget
for the archived means. For the power lower bound, both
signals take their negative offsets because both remain
positive. The voltage upper bound uses the positive
voltage offset. The two voltage calculations differ by
one tick on the original 0.1 mV grid, so the exact power
and cap solvers work on the same downward-shifted traces.

The independent ±50 µA case consumes the full
quarter-current tolerance. The previously certified exact
equality exclusion applies through 120 strings at the
registered maximum voltage.

These are deterministic sensitivity cases. The radii come
from the displayed increments and calibration remains open.
