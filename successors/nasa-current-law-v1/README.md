# Does battery thermal transfer depend on the current law?

This experiment replays the 400 NASA discharges already used in the
temperature-transfer study. It holds each fold's calibrated cooling time
fixed and tests three forms for heating. The forms use absolute current,
squared current and a nonnegative combination of both. Each forecast
starts at the first measured temperature and uses origin current for each
subsequent interval. Later temperature readings score the forecast.
[Frozen protocol](protocol.json) ·
[Prior study](../nasa-thermal-transfer-v1/README.md)

A fixed-amplitude on/off current makes its magnitude and square
proportional. Real currents can deviate from that relation. The study reports
the separation of the two response columns in each training fold along
with the held-out scores. The fitted terms are effective temperature
response coefficients. An energy balance can include distinct sources
of heat generation that these measurements alone cannot resolve.
[NASA measurements](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets) ·
[General battery energy balance](https://doi.org/10.1149/1.3493755)

Replay with Python 3.11 or 3.12 from this directory.

```sh
python3 -B run.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
