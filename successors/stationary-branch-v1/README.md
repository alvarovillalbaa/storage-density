# EN02 symmetric stationary branch v1

Last updated: 2026-11-19

This isolated successor extends the closed [finite-gradient study](../finite-gradient-v1/README.md)
from linear modes/trial profiles to amplitude-parametrized mean-half stationary
profiles. Read the [derivation and proof limits](reference.md), [protocol](protocol.json)
and [inputs](inputs.json). Forty-two authored amplitude cards retain refusals;
three replication slots per card distinguish stationarity from global minimality.
No full finite-domain phase map, physical coefficient or measured validation is
claimed. Earlier studies and first outcomes remain immutable.

The root execution script records development controls and source freeze before
the full matrix. Then study and separate logarithmic-potential audit capture
their first outcomes exclusively. Replays require external SHA256 pins:

```sh
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

The [findings](../../docs/results/2026/11-19/stationary-branch-findings.md)
and [verification](../../docs/results/2026/11-19/stationary-branch-verification.json)
record all cards, exact bounds, independent checks and preserved provenance.
Source export and a fresh installation remain a separate storage-gated boundary.
