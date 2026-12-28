# Continuous energy balance of the frozen voltage proxy

This successor integrates the current-conditioned Rint/one-RC equations
continuously under the parent's piecewise-linear current. It separates terminal
work, series-resistor dissipation, branch-resistor dissipation and the RC storage
functional. It compares that integral with the earlier product of interpolated
nodal voltage/current. No parameters are refitted and the earlier failed voltage
target remains failed.

Read [reference.md](reference.md), [protocol.json](protocol.json) and
[source-contract.json](source-contract.json). All 112 discharges from the four
already exposed source-labeled cells are reused with both frozen models. This
is numerical model analysis, not a new holdout or an experiment. Effective
charge-trend work and circuit storage are not identified chemical energy,
physical capacitance or calorimetry. No thermal, aging, pack or operating claim
follows.

Primary integration uses degree-20 analytic Taylor polynomials on subintervals
with h/tau <= 1/4, exact polynomial integrals and explicit truncation estimates.
A separate Decimal70 route uses closed exponential moments and the charge-work
primitive. Its numerical agreement is distinct from physical waveform accuracy
between measured samples. The shared frozen MATLAB reader remains trusted.

```sh
# From this directory, existing Python 3.11+ only:
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 SHA
python3 -B study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

Freeze before source evaluation. First claims/results are exclusive; failures
must be retained. Changing frozen code or thresholds requires a successor.
No download, installation, copied source export or fresh-install proof is
authorized under the failed Storage Guard.
