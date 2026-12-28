# Voltage-floor protection with periodic reads

The [continuous comparator study](../stanford-switch-latency-v1.0.1/README.md)
assumes a threshold crossing can latch a command immediately. Here the first
read has an unknown phase and successive reads have a fixed period. This
isolates the additional timing uncertainty on the same interpolated traces.

For a given threshold, every qualifying time before the command deadline
covers its corresponding read phase modulo the period. A threshold works
for every phase exactly when those projected intervals cover the phase
circle. The study retains an explicit uncovered phase at one millivolt
below the minimum. A separate control requires the entire last period
to qualify and therefore supplies a sufficient guard.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_cadence.py replay --freeze-sha256 <pin-from-verification>
python3.12 -B audit_cadence.py --freeze-sha256 <pin-from-verification>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-switch-cadence-findings.md) ·
[Verification](../../docs/results/2026/11-26/stanford-switch-cadence-verification.json)
