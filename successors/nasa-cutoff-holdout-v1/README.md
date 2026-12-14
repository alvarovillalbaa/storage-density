# Held-out cells at 4 °C and nominal 2 A

The previous cutoff study reused eight exposed cell histories. This study
evaluates the same four voltage shapes and frozen gains on B0049 through
B0052. The source documentation describes 4 °C and a nominal 2 A load
with distinct final voltage settings. It also reports some abnormally
low-voltage and low-capacity discharges. The study retains them.
[Protocol](protocol.json) · [Acquisition](source/acquisition.json) ·
[NASA archive catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)

Each gain is the mean of the four prior leave-one-cell-out fits from one
condition and objective. The measured first voltage initializes the model
and the measured current drives it. All later target voltages are used
only for scoring. The 60-second screen and 2.7 V threshold come from the
earlier study. Replay with the archived source and Python 3.11 or 3.12.

```sh
python3 -B study.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
