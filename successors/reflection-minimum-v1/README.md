# EN02 reflection minimum, version1.0.0

The [derivation](reference.md) combines an all-field reflection inequality with
a half-interval variational characterization of the accepted mean-half stationary
branch. The [protocol](protocol.json) retains all42old amplitude cards and126
replication roles,all147views/1470source states,and36authored gate-sharpness probes.
Below the reflection gate,global minimality is explicitly left open;stationarity
and a minimum within a symmetry class are distinct from a full global minimum.

Use existing stdlib runtimes from the owner,with bytecode writes disabled:

    python -B -m unittest discover -s successors/reflection-minimum-v1/tests
    python -B successors/reflection-minimum-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
    python -B successors/reflection-minimum-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT

The [findings](../../docs/results/2026/11-21/reflection-minimum-findings.md)
link exact source/version pins,all outcome tables and preservation evidence.
Capture creates exclusive first outputs;replay compares canonical bytes.
No old period solve,numerical energy sign or source label is rewritten.
No physical chemistry improvement or native/consumer admission is established.
Source export/fresh installation remain separately subject to Storage Guard.
