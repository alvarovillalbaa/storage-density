# Finite spatial scales and quantile coordinates

Last updated: 2026-11-22

This successor supplies the missing spatial scale of all 48 positive-depth
finite-wall profiles. All 67 period jobs, including 19 old amplitude controls,
pass the first complete calculation and independent audit. The 12 infinite
limits and 23 old no-orbit cards remain separate. No physical length is fitted.

Read the [derivation](reference.md), [frozen protocol](protocol.json),
[study](results/study.json), [independent audit](results/audit.json),
[findings](../../docs/results/2026/11-22/finite-scale-findings.md),
[tables and explicit cohort dimensions](../../docs/results/2026/11-22/finite-scale-analysis.json)
and [owner receipt](../../docs/results/2026/11-22/finite-scale-verification.json).
The source interval names are preserved: the raw study count finite_source_roles
means all 60 inherited rows, including limits; the protocol's 48 means positive
finite profiles. The analysis exposes both dimensions explicitly.

The new stiffness intervals apply the accepted reflection theorem to 44 of
48 profiles, certifying global mean-half minima within this model. Four remain
below that theorem's gate and retain only antisymmetric-class minimality.
The lower-to-upper travel T is half the full reflected cycle, which is 2T.
Quantile widths and positions now have unit-domain coordinates; they are not nm.

The full runtime and artifact verification is recorded in the owner receipt.
Existing-interpreter readbacks, without installing dependencies:

```sh
python3 -B -m unittest discover -s successors/finite-scale-v1/tests/unit
python3 -B tools/analyze_finite_scale.py --check
python3 -B tools/check_finite_scale.py contracts --check
```

Full source-study/audit replay additionally requires all three immutable pins
in the findings. Captures are exclusive and must never overwrite first outcomes.
Frozen scientific changes require a successor version. Physical gradient length,
temperature, kinetics, off-half behavior and the remaining global-minimum
questions stay open. No native/consumer admission, installation, publication,
hardware authority or recovered-laptop merge is implied.
