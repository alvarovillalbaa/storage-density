# Hakadi power margin at the voltage crossover

The [voltage crossover](../hakadi-charge-voltage-tolerance-v1/README.md)
established the first eligible cap for 80, 81 and 82 strings.
This study maximizes the archive's terminal charge power
at those caps and at caps 1 mV higher. The difference
between the two cells' mean currents remains bounded by
100 µA in each 2.5-second quarter.

The previous rational starts provide an initial lower
bound. Exact quarter-current intervals and cubic power
bounds eliminate boxes that cannot improve it. The
best remaining box sets a rigorous upper bound. The
study targets a width of 1 mW at the pack terminals.
The same fixed TalTech requirement is subtracted from
both power bounds to obtain the modeled margin.

```sh
python3.12 -B successors/hakadi-charge-power-headroom-v1/run_headroom.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-power-headroom-v1/run_headroom.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
