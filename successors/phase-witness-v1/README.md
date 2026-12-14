# All-root phase-witness reference v1

This successor tests whether same-composition minimum-G root selection can
miss a lower-G species-conserving split. Read [protocol](protocol.json) and
[derivation](reference.md). All roots are retained;negative sampled TPD values
trigger exact-feasible finite split attempts. A missing witness never certifies
stability,and a found witness is not an optimized phase-equilibrium solution.

There are420 authored bulk screens and63 exposed prior stationary screens.
The base1008 EOS compositions are shared across9 daughter compositions and
references;outcome-dependent complements are added without duplicating states.
New3/5MPa anchors extend this version's computational domain only. Prior
sources,pressure bounds and first outcomes remain unchanged. Interactions
remain authored,with no empirical phase/mixture/device or operating authority.

```sh
python -B -m unittest discover -s successors/phase-witness-v1/tests/unit
python -B successors/phase-witness-v1/study.py seal
python -B successors/phase-witness-v1/study.py capture --freeze-sha256 FREEZE
python -B successors/phase-witness-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/phase-witness-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/phase-witness-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use existing Python3.12/3.11 runtimes without installation. First attempts are
exclusive,replay read-only. Scientific changes after freeze require a successor
and deviation;first source,outcomes,negative and inconclusive findings stay.
