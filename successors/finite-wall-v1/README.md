# Finite stationary interface widths

Last updated: 2026-11-22

This successor quantifies when an infinite-line wall approximates a finite
Neumann stationary interface in the same authored regular-solution model.
All four potentials and three old bulk quantiles remain. Four positive depth
fractions supply 48 implicit finite profiles; 12 zero-depth controls retain
the infinite-line limit. Every finite normalized width is strictly larger.

Read the [derivation](reference.md), [frozen protocol](protocol.json),
[study](results/study.json), [independent audit](results/audit.json),
[findings](../../docs/results/2026/11-22/finite-wall-findings.md),
[exact tables](../../docs/results/2026/11-22/finite-wall-analysis.json) and
[owner verification](../../docs/results/2026/11-22/finite-wall-verification.json).
The complete old 42-card/126-quantile overlay retains 15 strict crossings,
42 non-crossings and 69 source no-orbit roles. No old classification changes.

Widths are divided by the intrinsic epsilon=sqrt(b)/pi scale. The exact finite
b is defined implicitly by the unchanged period theorem, without a new numeric
period or stiffness computation. Stationarity does not supply global minimality,
physical nanometres, kinetic stability or battery improvement.

Existing-interpreter checks, without installation:

```sh
python3 -B -m unittest discover -s successors/finite-wall-v1/tests/unit
python3 -B tools/analyze_finite_wall.py --check
python3 -B tools/check_finite_wall.py contracts --check
python3 -B tools/check_finite_wall_negative_metadata.py --check
```

The negative-metadata checker verifies the accepted successor of the raw
mutation receipt. The raw scientific refusals remain unchanged; its metadata
correction describes fail-fast execution accurately. Full study/audit replay
also requires the exact three SHA-256 pins in the analysis. Captures are
exclusive; frozen mathematical changes require another version. All earlier
failures, source intervals, labels and calibration gaps remain.
