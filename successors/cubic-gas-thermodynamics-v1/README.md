# Cubic gas thermodynamics v1

Last updated: 2026-11-17

This EN-02 successor adds a single pure-fluid Peng–Robinson residual model to
the existing NIST molar H2/O2/H2O chemical reference at18 reused conditions.
It also compares nine dimensionless water residual states against the earlier
IF97 producer. Read [reference and limits](reference.md), [parameters](parameters.json),
[source bindings](source-contract.json) and [frozen protocol](protocol.json).
No empirical validation, installed pack or propulsion performance follows.

Both old producers remain immutable. Only residual departures are added to the
NIST reference; no absolute IF97 property or CoolProp ideal reference is mixed in.
Pure reservoirs are separate, and the admitted vapor must be mechanically stable
and have minimum Gibbs among the PR stable roots. This is model-form sensitivity,
not an accuracy-qualified EOS release or a new independent physical confirmation.

Using an existing Python3.11+ runtime from this directory:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
```

Inspect the raw `freeze.json` SHA256, then capture once:

```
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

STUDY and AUDIT are digests of the retained first report bytes. Capture/audit
claims are exclusive and survive failure or interruption. Never remove a claim
to retry; post-outcome correction needs a successor and deviation record.
Replay is read-only and checks complete report bytes on the exact frozen source.
No package installation, network runtime, shared environment mutation or source
export is needed. FND-01 envelope validation, if run separately, proves declared
integrity only. It does not establish scientific accuracy.
