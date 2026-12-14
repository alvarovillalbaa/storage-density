# Oxygen-vle-v1

This EN02 successor adds finite binary O2/water coexistence and an apparent-
Henry decomposition to the [published-mean intake](../oxygen-observation-v1/README.md).
Two exposed source anchors and three authored active interaction cards give
six candidates. All prior models,pressure gates and first outcomes stay intact.

[Derivation](reference.md) separates finite liquid composition,mixed-vapor
fugacity and estimated vapor composition. The source-like calculation uses
explicit PR/IAPWS substitutes,not the unavailable original reduction inputs.
No fitted interaction,independent holdout or measured accuracy is claimed.

The [protocol](protocol.json) registers two different nonlinear solvers,
finite common-plane probes and exact constructed-parcel checks before capture.
Offline stdlib commands from this directory:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims and outputs are exclusive. Frozen corrections require a successor
and deviation record. [Development](development.json) uses distinct analytic
K-ratio fixtures;[raw upstream bindings](source-contract.json) retain provenance.
No experimental,device or operating qualification follows.
