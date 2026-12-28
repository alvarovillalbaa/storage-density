# GITT pulse and relaxation with a common slope

EN-02 tests the isolated rectangular-pulse diffusion shape against
the recorded NMC811/graphite cell voltages. A single signed slope is
required across each registered pulse and rest window, with separate
offsets and both switching times allowed to vary. The results keep
whole-box exclusions, legal witnesses and unresolved comparisons
traceable by pulse and clock window.

- [Model and certificate derivation](reference.md)
- [Protocol](protocol.json)
- [Study](results/study.json)
- [Arithmetic and source audit](results/audit.json)
- [Findings](../../docs/results/2026/11-24/gitt-shared-slope-findings.md)

From this directory, pass the freeze digest from the
[owner verification](../../docs/results/2026/11-24/gitt-shared-slope-verification.json)
in `GITT_SHARED_SLOPE_FREEZE_SHA256`.

```sh
python3 -B run.py replay --freeze-sha256 "$GITT_SHARED_SLOPE_FREEZE_SHA256"
```
