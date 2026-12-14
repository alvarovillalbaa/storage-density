# Exact four-quarter matching at the next Hakadi string counts

The [quarter-window study](../hakadi-charge-quarter-window-v1/README.md)
excludes the earlier half-window minima. This successor checks the
next two counts per cap against the same terminal power requirement
and exact equality of all four current means.

On each eligible piece, a quarter mean is a quadratic in the window
start. For two normalized starts, the four equalities are linear
in their two coordinates and the squares of those coordinates.
Full rank gives a single rational candidate. With one free parameter,
two quadratic identities impose consistency with the squared
coordinates. Exact rational or quadratic algebra checks every
isolated root, including the terminal power at its actual start.
A separate bounded search subdivides lower-rank pieces when
their interval bounds overlap.

Results retain sufficient witnesses, exclusions and any remaining
unresolved boxes. These decisions refer to independently recorded
trace windows and the original declared interpolation.

```sh
python3.12 -B successors/hakadi-charge-quarter-exact-v1/run_exact.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-quarter-exact-v1/run_exact.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
