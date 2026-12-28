# Hakadi quarter-current tolerance and TalTech string counts

The [exact current frontier](../hakadi-charge-quarter-frontier-v1/README.md)
excludes 120 strings. This study evaluates the same terminal
power and voltage requirements at 100 µA of allowed absolute
difference in each 2.5-second mean. This tolerance equals one
displayed current increment in the Hakadi archive.

The power-only lower count and the earlier exact-half witness
count either coincide or are separated by one string. Only
that smaller count needs a new scan. Exact quarter intervals
and cubic upper bounds screen pairs of start pieces. Exact
evaluation of rational starts provides witnesses. The solver
bisects the longer side of a surviving box until it excludes
the case, encloses the best discrepancy within 1 µA, or reaches
the registered refinement limit.

This sensitivity applies to the independently measured
windows under the declared interpolant and fixed dispatch.

```sh
python3.12 -B successors/hakadi-charge-quarter-tolerance-v1/run_tolerance.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-quarter-tolerance-v1/run_tolerance.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
