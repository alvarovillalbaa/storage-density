# Oxygen-observation-v1

This EN02 successor acquires the complete26-row pure-water oxygen block from
the public-domain Cramer1982 report. It retains source means separately from
unavailable raw replicates and records overlap with the exposed IAPWS fit.
Two rows enter the existing computational domain;the other24 remain explicit
domain exclusions. No independent validation or parameter fit is claimed.

[Source and comparison boundary](reference.md),[transcription](observations.json),
[source audit](source-audit.json) and [protocol](protocol.json) preserve units,
total pressure,temperature-scale ambiguity and source vapor-reduction assumptions.
Nominal pressure diagnostics do not silently equate those means with exact
infinite-dilution measurements. Earlier studies remain unchanged.

Offline commands from this directory:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims and outputs are exclusive. Frozen corrections need a successor
and deviation. [Development](development.json) uses distinct pseudo observations;
[upstream hashes](source-contract.json) bind exposed software and coefficients.
No new environment,hardware or operating permission is created.
