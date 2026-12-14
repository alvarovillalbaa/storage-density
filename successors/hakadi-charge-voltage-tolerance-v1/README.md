# Voltage crossover with quarter-current tolerance

The [fixed-cap study](../hakadi-charge-quarter-tolerance-v1/README.md)
found the minimum string count at four voltage caps with
100 µA of allowed absolute difference in each quarter mean.
This study fixes that tolerance and searches the 0.1 mV cap
grid for the first admissible cap at 80, 81 and 82 strings.

An eligible pair of prior window supports supplies an upper
cap. Bounds from exact quarter-current intervals, the
cubic power curves and the maximum per-cell voltage over
each window eliminate pairs throughout the domain. The
voltage lower bound uses the portions shared by every
window in a start piece and the minima of the rolling
endpoint voltages. Subdivision retains a lower voltage cap
until the data exclude it or provide an attaining pair.

A one-tick bracket establishes the first admissible grid
cap. The result uses the same fixed TalTech requirement
and independently measured archive windows.

```sh
python3.12 -B successors/hakadi-charge-voltage-tolerance-v1/run_voltage_tolerance.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-voltage-tolerance-v1/run_voltage_tolerance.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
