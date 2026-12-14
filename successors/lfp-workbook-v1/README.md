# Source workbook and LFP representation reconciliation

Last updated: 2026-11-20

This additive intake acquires the exact small source XLSX already listed in
the old Git tree. It reads the Header and compares all numeric cells of the
four existing LFP sheets with the unchanged CSV sources. No other chemistry
curve or new specimen is analyzed. Earlier models and outcomes remain frozen.

Read [acquisition plan](acquisition-plan.json), [first transport failure](acquisition-fetch-v1-failure.json),
[explicit-base64 successor](transport-plan-v1.0.1.json), [acquisition receipt](acquisition.json),
[Header transcription](header-transcription.json), [source review](source-review.json),
[protocol](protocol.json), [source binding](source-binding.json) and [freeze](freeze.json).
The [report](results/study.json), [full cell tape](results/cell-comparisons.json.gz)
and [audit](results/audit.json) retain all selected comparisons. See
[findings](../../docs/results/2026/11-20/lfp-workbook-findings.md).

```sh
python3 -B -m unittest discover -s successors/lfp-workbook-v1/tests/unit
python3 -B successors/lfp-workbook-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/lfp-workbook-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Header equipment specifications are source reports, not per-point calibrated
uncertainty. The selected input range, raw processing chain, physical serial,
lot and article-row mapping remain unknown. A declared decimal rendering map
cannot authenticate an export algorithm or battery physics. No native parameter,
equilibrium, RC fit, chemistry ranking, pack inference or operating authority is admitted.
