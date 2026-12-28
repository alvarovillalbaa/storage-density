# Gain intervals for timing a battery cutoff

Use the same four frozen voltage models, the close-to-2.7 V event
window, and the 4 °C nominal 1 A and 2 A archives. For the fixed
piecewise linear modeled voltage, write D(t) for its drop from the
initial voltage and y for the drop needed to reach the cutoff. For
a gain g, the stop is the first time g D(t) reaches y.

A stop by time U requires g times the maximum drop through U to
reach y. A stop no earlier than L requires g D(t) to remain strictly
below y for every t before L. The equality at L is admissible when
the maximum there is attained for the first time at L. A censored
record imposes a strict upper bound when its maximum drop is positive.
These bounds allow an exact sweep of all possible gains.

The study reports the most events within a minute using a common
gain, an independent gain per cell, and unrestricted gains per
discharge. The nominal 1 A cohort alone chooses the transferred
factor. All nominal 2 A outcomes were exposed in the earlier study.
[Protocol](protocol.json) · [Parent study](../nasa-cutoff-holdout-v1/README.md)

```sh
python3 -B experiment.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
