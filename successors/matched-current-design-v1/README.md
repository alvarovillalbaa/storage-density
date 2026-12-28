# Exact matched-current design

Version: `en02/matched-current-design/1.0.0`.

The [protocol](protocol.json) fixes all924patterns,four retention cards and two
initial-state cards before calculation. The [derivation](reference.md) defines
the input-only nuisance profile and its finite-library maximin objective.
The [source binding](source-binding.json) and [freeze](freeze.json) precede the
first [capture](results/study.json) and [independent audit](results/audit.json).

```sh
python3 -B -m unittest discover -s successors/matched-current-design-v1/tests
python3 -B successors/matched-current-design-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/matched-current-design-v1/audit.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

This is an authored mathematical sensitivity study,not a new-cell evaluation,
measured resistance confidence or instruction to run a physical experiment.
No hardware or operating authority is provided. Earlier outcomes stay frozen.
