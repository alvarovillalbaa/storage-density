# GITT peak-rate limits transferred between measurements

The earlier [voltage-slope comparison](../gitt-slope-range-v1/README.md)
allowed each pulse–rest window to choose a different peak decline rate.
This study uses the maximum rate needed to fit the other measurement
files at the same residual and under the same history assumption.
All five source files take a turn as the held-out record. The files
contain pulses with different rest durations from one full cell.
[Original cell data](https://data.mendeley.com/datasets/98thdkgp8z/1)

Each target is evaluated at its transferred cap using the same
midpoint clock, paired voltage windows and constraints used in the
earlier study. The slope and other coefficients remain free to fit
the target voltage samples. The comparison reports feasibility at the
given cap and how much the cap constrains the fitted slope.

A compatible role retains directed extrema and feasible endpoints.
An excluded role retains a short infeasibility certificate. A role
whose inner and outer systems disagree remains indeterminate under
the registered discretization. The audit independently reconstructs
the training maxima and checks the target certificates against the
recorded voltage coordinates.
[Protocol](protocol.json)

Replay from this directory with Python 3.11 or 3.12.

```sh
python3 -B run.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
