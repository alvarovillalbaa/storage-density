# Finite-domain regular-solution gradient study

The [protocol](protocol.json), [inputs](inputs.json) and [derivation](reference.md)
separate three questions: complete infinitesimal cosine spectra, a sufficient
global uniform-minimum certificate, and explicit finite-amplitude trial energy.
All 70 continuous spinodal profiles, 1,470 modal cases and 280 trial slots remain.
The omitted infinite modal tail is certified; marginal modes and exact ties
are retained. No nonlinear simulation or finite-domain miscibility solver is used.

The independent audit imports neither primary model nor study. Standard-library
execution is offline. First outputs are exclusive and later scientific changes
require a successor/deviation. The parent bulk model, measured-source studies
and native pack SDK remain unchanged.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Inputs are dimensionless authored cards. No material coefficients, physical
lengths/times, source OCV, current thresholds, phase-equilibrium endpoints,
device performance or operating authority are established.
