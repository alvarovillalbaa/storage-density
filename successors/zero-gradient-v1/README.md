# Zero-gradient attainment and the bulk-hull limit

Version `en02/zero-gradient/1.0.0`, 2026-11-20.

The [reference](reference.md) distinguishes an attained measurable two-phase
mixture from an unattained infimum over continuous H1 fields at zero gradient
stiffness. It also resolves the singular critical endpoint excluded by the
[sixth-order stage](../zero-quartic-sixth-v1/README.md), and constructs explicit
positive-stiffness recovery bounds. All 147 inherited parameter views and
1,470 prior state labels remain. These are dimensionless variational results,
without a material calibration or physical interface width.

See the [protocol](protocol.json), [deviation](deviation.md),
[study](results/study.json), [audit](results/audit.json),
[findings](../../docs/results/2026/11-20/zero-gradient-findings.md) and
[verification](../../docs/results/2026/11-20/zero-gradient-verification.json).

```sh
python3 -B -m unittest discover -s successors/zero-gradient-v1/tests/unit
python3 -B successors/zero-gradient-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/zero-gradient-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use exact pins from verification. Existing runtimes suffice; no environment,
installation or source acquisition is needed. Primary and auditor share accepted
source intervals and written theory; the auditor imports no primary model.
Independent Decimal/root/polynomial checks are not a formal proof checker or
empirical validation. Source export/fresh installation remain storage-gated.
