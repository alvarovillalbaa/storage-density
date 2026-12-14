# Prefix-conditioned initial-state diagnostic

This additive study asks whether an anchored initial-state scalar estimated
from early voltage observations improves the frozen one-RC proxy on a common
later suffix. It uses 30/100/300 s prefixes and scores the identical original
samples after 300 s for every prefix. All 112 discharges and four source-labeled
cells were exposed previously. This is chronological within-record diagnosis,
not independent cell validation or a new confirmatory holdout.

Read [reference.md](reference.md), [protocol.json](protocol.json) and
[source-contract.json](source-contract.json). Global charge-trend/resistance
coefficients and tau=100 s stay frozen. A new signed scalar is estimated from
each record's permitted prefix, with no clipping or cutoff selection. The
comparator estimates a constant forecast bias from exactly the same samples.
A separately labelled suffix oracle fits future labels to quantify the best
in-sample error within the initial-state scalar family; it is not a forecast.

The prediction path uses the complete observed current path and V0, then only
permitted prefix voltage for conditioning. Future voltage is used for scoring
and the separate oracle only. This is not prediction under an unknown load.
The identified scalar is conditional on a fixed empirical trend and cannot
establish physical initial polarization, absolute OCV/SOC or material parameters.
The earlier zero-state comparison and continuous-energy first results remain
unchanged.

Primary fsum scalar projections are checked with separate Decimal70 states,
gains, projections and errors. Authored controls include future-voltage
mutation, anchor preservation and deterministic noise amplification. Freeze
local code/protocol before the first new outcome capture; source knowledge is
disclosed. Failed cases and first attempts must remain intact.

```sh
# From this directory, existing Python 3.11+ only:
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 SHA
python3 -B study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

No download, installation, copied source export, physical experiment, thermal or
life validation, operating authority or publication follows from this study.
