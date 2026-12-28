# Common-rate power and surface rise on the Stanford traces

At a specified dwell, each original fixed-current discharge supplies
one power ceiling and one minimum surface-rise allowance. Both are
prefix extrema and retain the time of first attainment. A value
equal to its limiting threshold is eligible when the first touch is
exactly at the end of the dwell. The 3.0 V requirement applies
throughout the same prefix.

Intersect the regions for the six specimens separately at each
rate. Their union describes all six with one common rate. Also keep
the wider region where each specimen may select its own original
rate from the archive. Both constructions use the same observed
cell IDs and never interpolate between 1C and 3C.

Voltage and current are reconstructed linearly within sample
intervals. Their product is quadratic, so its minimum considers
interior stationary points. Surface rise uses the opening sample
and separate errors of up to 0.25 K at each measurement. The
adverse and favorable corners apply opposite errors to the opening
and subsequent samples, with interpolation in the first interval.
The exercise inherits the specimen masses and ±25 mV voltage
offset from the earlier [prefix study](../stanford-electrothermal-prefix-v1/README.md).

This is a replay of two measured rates in the published
[Stanford discharge campaign](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/).
The cell-level regions apply to these eighteen specimens under the
declared reconstruction and reading-error sensitivities. Interior
cell temperature, pack overhead, other rates, and closed-loop
output remain outside the comparison.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_frontier.py replay --freeze-sha256 <pin>
python3.12 -B audit_frontier.py --freeze-sha256 <pin>
```
