# Complete GITT rest-shape and spectral gates

Last updated: 2026-11-21

This additive EN-02 study uses every recorded rest in the already recovered
NMC811/graphite electrical cohort. The [protocol](protocol.json) registers two
voltage orientations, four authored error budgets and three source-index strides.
The [theory](reference.md) gives exact whole-rest shape optima and a stronger
necessary local positive-spectrum gate. [Source review](source-review.md)
keeps these conditional tests separate from physical RC identification.

The [findings](../../docs/results/2026/11-21/gitt-shape-findings.md) own the
results. [Study](results/study.json), [audit](results/audit.json) and complete
[candidate masks](results/quartets.csv.gz) retain all roles and clock refusals.
Sparse primal/dual certificates reconstruct every fitted point from the old
source table without copying it or executing a source notebook.

Replay with explicit hashes from the
[owner receipt](../../docs/results/2026/11-21/gitt-shape-verification.json):

```sh
python3 -B successors/gitt-shape-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/gitt-shape-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3 -B tools/analyze_gitt_shape.py --check
python3 -B tools/check_gitt_shape.py negative --check
```

No compatible shape or quartet admits a physical spectrum, equilibrium,
diffusion coefficient, R0, chemistry ranking or pack model. Physical validation,
independent review and operating authority remain separate gates.
