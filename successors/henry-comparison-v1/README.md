# Henry-comparison-v1

EN02 compares its inherited PR gas-water infinite-dilution Henry constants with
an external IAPWS correlation, at500/550/600K and matched pure-water saturation
pressures. All seven authored interaction cards are retained without fitting.
The [protocol](protocol.json) freezes42 comparisons,8 public program checks
and126 finite-dilution numerical checks before registered calculation.

[Equations and provenance](reference.md), the [source card](iapws-card.json)
and [raw IAPWS PDF](sources/HenGuide.pdf) define the observable,units and
applicability. This is a published-correlation comparison,not a new raw-data
holdout,finite-concentration mixture calibration or operating qualification.
The earlier [two-phase candidates](../phase-equilibrium-v1.0.1/README.md)
remain frozen and retain their original limits.

Run from this directory with external raw hashes:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims/outputs are exclusive writes. Corrections require a successor
version and deviation. [Development evidence](development.json),
[source inspection](source-audit.json) and the [upstream raw contract](source-contract.json)
keep pseudo tests,public verification,model arithmetic and external comparisons
distinct. Domain execution is offline stdlib; no provider or new installation.
