# Direct range transport for the registered new-cell comparison

This successor changes only the public-source transport. The original
[scientific registration](../new-cell-transfer-v1/registration.json), selected
B0045–B0048 package, four model coefficient packets, metrics and thresholds
remain unchanged. Earlier DNS failures and the rejected escalation remain.

A normal `curl -IL` now reaches the registered public object and echoes its
original ETag and 209,708,670-byte length. The preceding `curl -ILsS` invocation
still failed DNS. No escalation, alternative host, source substitution or full
archive transfer is used. The NASA catalog was inspected again and still names
the battery archive. Public availability does not resolve redistribution rights,
physical sample independence or sensor uncertainty.

The frozen operator prints direct managed `curl -LsS` commands. Execute each
once and record its actual terminal return code. It requires HTTP206, exact
Content-Range, original If-Match/ETag and byte length. The first 256-byte local
ZIP header determines the already-registered compressed range. Frozen DEFLATE,
CRC and inner member checks run before source admission; numeric MAT fields
are not decoded during acquisition. The complete 209MB archive is never fetched.

The temporary compressed range and headers are deleted after terminal recording
and successful exclusive source admission. The selected inner ZIP remains once
in the original scientific stage, as required by its offline reader. No MAT
files or normalized sample traces are copied to disk. Failed transfers remain
explicit and do not trigger retries or replacement cells.

Read [protocol](protocol.json), [deviation](deviation.json),
[source bindings](source-binding.json), [freeze](freeze.json),
[findings](../../docs/results/2026/11-19/new-cell-recovery-findings.md) and
[verification](../../docs/results/2026/11-19/new-cell-recovery-verification.json).

```sh
python3.11 -B transfer.py prepare --freeze-sha256 TRANSPORT
# Execute the printed header GET once;record its actual terminal code.
python3.11 -B transfer.py record-header --freeze-sha256 TRANSPORT --returncode CODE
# Execute the printed compressed-range GET once.
python3.11 -B transfer.py admit --freeze-sha256 TRANSPORT --returncode CODE
# Read the admitted SOURCE-README and record applicability before evaluate.
```

The old stage's commands then run unchanged with external registration and
source-admission hashes. A new local decode is a transfer test against additional
source labels, not a new laboratory experiment or a globally untouched holdout.
No new model fit, physical parameter identification, chemistry ranking, pack,
thermal, lifetime, hardware or operating claim is authorized by this transport.
