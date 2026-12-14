# Calibrate the first voltage cutoff with a single drop scale

The earlier study retains 400 NASA discharges and four fixed voltage
paths conditioned on measured current. Each new fit multiplies only
the modeled voltage drop from the initial reading. One criterion fits
the full curve. Another fits the running maximum drop at the measured
2.7 V crossing and penalizes a predicted stop in records that end
above that threshold.
[Frozen comparison](protocol.json) ·
[Previous cutoff study](../nasa-cutoff-energy-v1/README.md) ·
[NASA dataset](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

Each held-out cell is compared against fits from other cells in the
same condition and a cutoff fit from the opposite condition. Every
run retains the original current trajectory and finite record support.
The event comparison uses a fixed one-minute window.

Replay from this directory with Python 3.11 or 3.12.

```sh
python3 -B run.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
