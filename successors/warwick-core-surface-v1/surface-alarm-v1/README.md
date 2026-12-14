# Can a single surface threshold distinguish core warming?

This successor uses the [published Figure 17](https://wrap.warwick.ac.uk/id/eprint/167265/)
and the registered envelopes for its 42 cell-cycle windows. The earlier
comparison found columns where the core exceeded a reference temperature
while the surface stayed below it. Here every static surface threshold is
eligible, with a common threshold across panels and separate within-cell
readouts. The primary core reference is 31 °C after widening each channel
by an additional ±0.25 K. Retain 30 °C and the figure-only comparisons.

At each jointly legible column, classify the core as above the reference
when its whole interval is strictly above it, or below when the whole
interval is strictly below it. Retain the remaining columns as unresolved.
The static surface rule fires at or above its chosen threshold. For each
resolved core class, keep both the number of guaranteed fires and the
number of possible fires. They change only as the threshold moves above
an interval endpoint, so the complete profiles use right-closed steps
and cover the real line. Counts are display columns in repeated cycles.

The highest threshold that guarantees an alarm on every resolved hot
column is their minimum surface lower bound. This choice also minimizes
possible cool alarms among thresholds with that guarantee. Conversely,
guaranteeing silence on every resolved cool column requires a threshold
strictly above their maximum surface upper bound. The extrema give a
separate inversion test. A cool column with surface lower bound at least
as high as the surface upper bound of a hot column precludes perfect
separation even for the most favorable readings in those two envelopes.

This is a retrospective static classification of the plotted experiment
using marginal temperature enclosures. It leaves calibration, raw alarm
timing, unresolved columns, and transfer to other equipment open.

```sh
python3.12 -B -m unittest
python3.11 -B alarm.py replay --freeze-sha256 <pin>
python3.12 -B audit_alarm.py --freeze-sha256 <pin> --study-sha256 <pin>
```
