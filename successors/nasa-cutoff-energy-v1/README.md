# Energy at the first recorded voltage cutoff

The existing four current-conditioned cell-voltage models were
previously scored over each complete measured discharge. Here every
curve also has its own first crossing of 2.7 V, with 3.0 and 3.3 V
as sensitivity points. All arms share the archived current path
and the first measured voltage. There is no new coefficient fitting.
[Frozen protocol](protocol.json) ·
[NASA source archive](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

The study distinguishes crossings, initial readings at or below
cutoff, and records that end above cutoff. It adds the energy error
at the measured stopping time to the energy change produced by moving
the stop along the predicted curve. These quantities are conditional
on interpolation and recorded support.

Replay from this directory with Python 3.11 or 3.12.

```sh
python3 -B run.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
