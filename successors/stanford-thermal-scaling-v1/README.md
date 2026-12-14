# Surface-temperature transfer from 1C to 3C

Use matched galvanostatic records of six cells for each of three
commercial cell models at nominal chamber settings of 5 and 25 °C.
Fit the same single-state surface-temperature equation to each 1C
record. Transfer the result to the matching 3C discharge and compare
holding the source term fixed, tripling it and multiplying it by nine.
All three laws have the same fit at the 1C calibration rate.
[Stanford discharge archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

The model relaxes temperature toward the chamber setting and adds
a nonnegative constant temperature-rise rate. The grid includes a
no-exchange limit. The first logged 3C surface temperature provides
the initial state. Evaluate five common times through four minutes.
Separate diagnostic arms use the current ratio at the first logged
sample of each trace. No 3C endpoint temperatures enter the fit.

The modeled source is a temperature rise per second. Cell heat capacity,
temperature gradients and separate heat-generation mechanisms remain
unidentified. The thermocouple measures a location on the cell surface.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) ·
[Findings](../../docs/results/2026/11-26/stanford-thermal-scaling-findings.md) ·
[Verification](../../docs/results/2026/11-26/stanford-thermal-scaling-verification.json)
