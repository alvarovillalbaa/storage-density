# Reactive homogeneous-mixture reference v1

This successor adds mixture activities and restricted H2/O2/H2O stationary
equilibrium candidates to the exposed pure-reservoir PR reference. Read
[protocol](protocol.json) and [derivation](reference.md). Binary interactions
are authored sensitivities,not measured inputs. Same-composition root admission
is not global phase stability;the equilibrium scope remains conditional.

The matrix has99 fixed mixture states,63 PR stationary candidates and9 ideal
controls. Trace unreacted fractions are retained. A closed2mol H2+1mol O2 parcel
has only three species and one homogeneous reaction coordinate. Fixed T/P does
not model adiabatic chemistry,kinetics or delivered device performance.

```sh
python -B -m unittest discover -s successors/reactive-mixture-v1/tests/unit
python -B successors/reactive-mixture-v1/study.py seal
python -B successors/reactive-mixture-v1/study.py capture --freeze-sha256 FREEZE
python -B successors/reactive-mixture-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/reactive-mixture-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/reactive-mixture-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use an existing Python3.12/3.11 runtime without installation. First seal/capture/
audit are exclusive;replay is read-only. Preserve all first outcomes and frozen
source. Scientific corrections require a successor and deviation. Empirical
mixture calibration,global reactive phase equilibrium and storage/device
performance remain separate open questions.
