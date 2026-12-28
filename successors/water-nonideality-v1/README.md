# Water nonideality v1

This independent EN-02 successor computes the residual water contribution
omitted by a pure ideal-gas water reference. It uses cited IAPWS-IF97 Region2
and reports its own ideal, residual and total properties on a mass basis.
[Reference and conventions](reference.md), [protocol](protocol.json),
[nine-state matrix](matrix.json), [source contract](source-contract.json).

The previous [gas thermodynamics stage](../gas-thermodynamics-v1/README.md)
remains immutable. Its NIST molar formation-reference values are not combined
with this model's absolute IF97 values. This stage supplies no full real-gas
reaction, measured pack performance or propulsion consumer.

The primary calculation differentiates dimensionless Gibbs energy analytically.
The independent checker instead builds exact rational Taylor jets of scalar
physical Gibbs energy. Both use standard-library code offline. Public IAPWS
program-verification points are development fixtures, not held-out measurements.
Long decimal outputs represent arithmetic precision rather than physical accuracy.

From this directory, using an already available Python3.11+ runtime:

```
python3 -B -m unittest discover -s tests
python3 -B study.py --self-test
python3 -B independent_check.py --self-test
python3 -B study.py seal
```

Sealing binds the 12 declared source/data/protocol files. Only after checking its
raw hash should an operator use `study.py capture --freeze-sha256 HASH` once.
The driver claims the attempt exclusively before evaluation and retains every
scheduled case, including failures. Never retry or overwrite a first attempt;
an interrupted claim remains evidence requiring investigation. The read-only
`study.py replay --freeze-sha256 HASH` compares the complete report bytes.
After checking the first study's raw digest, capture its independent audit once:

```
python3 -B independent_check.py --capture --freeze-sha256 FREEZE_HASH --study-sha256 STUDY_HASH --source-root ../..
python3 -B independent_check.py --check --freeze-sha256 FREEZE_HASH --study-sha256 STUDY_HASH --expected-report-sha256 AUDIT_HASH --source-root ../..
```

The second command independently recomputes and compares the first audit bytes.
Both report digests must come from the retained first outputs. FND-01 envelope
validation is a separate optional check using an existing compatible validator;
it proves neither these numerical properties nor physical accuracy.

No installation, network runtime, new environment or source export is required.
The numerical boundary refusal is explicit in the protocol. Liquid, two-phase,
metastable, ice, chemical-reference conversion, H2/O2 nonideality, hardware and
empirical uncertainty remain outside this release.
