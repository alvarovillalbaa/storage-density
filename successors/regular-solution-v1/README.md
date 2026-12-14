# EN02 bulk intercalation regular-solution reference

The [protocol](protocol.json),[inputs](inputs.json),[derivation](reference.md)
and [source review](source-review.json) separate homogeneous mixing from a bulk
two-phase convex envelope. The outputs are reduced potential and reversible
shape work, without a physical chemistry, OCV/SOC map or pack-energy prediction.
Old measured-data fits, failures and pack accounting remain unchanged.

After local freezing,with an existing Python3.11+stdlib runtime:

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

First captures refuse overwriting. The [findings](../../docs/results/2026/11-19/regular-solution-findings.md)
and [verification receipt](../../docs/results/2026/11-19/regular-solution-verification.json)
record the complete finite study and preserved source boundaries.
