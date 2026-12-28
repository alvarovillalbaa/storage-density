# Multi-pulse GITT diffusion memory

EN-02 reopens the same 380 pulse and relaxation roles with a separate
nonnegative tail amplitude for every earlier recorded pulse. It tests
which shared-slope exclusions survive the inherited clock uncertainty
and the extra diffusion history.

- [Model and proof](reference.md)
- [Frozen protocol](protocol.json)
- [Study](results/study.json)
- [Independent audit](results/audit.json)
- [Findings](../../docs/results/2026/11-24/gitt-history-findings.md)

Use the freeze digest in the
[owner verification](../../docs/results/2026/11-24/gitt-history-verification.json)
as the value of `GITT_HISTORY_FREEZE_SHA256`.

```sh
python3 -B run.py replay --freeze-sha256 "$GITT_HISTORY_FREEZE_SHA256"
```
