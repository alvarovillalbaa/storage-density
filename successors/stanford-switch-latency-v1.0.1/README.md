# Disconnect latency with explicit opening failures

The first capture halted because five traces were already below 3.0 V
at the first sample. This successor retains all 72 traces in the
opening results. It computes delay bounds only on the fixed subset with
in-domain openings and observed floor touches. It also retains delay
infeasibility within that subset.
[Failed attempt](../stanford-switch-latency-v1/results/first-attempt-failure.json)

The [original model](../stanford-switch-latency-v1/README.md) defines first
touch, the static bias box, time interpolation and terminal work. The
analytic calculation uses prefix minima. The independent audit scans
the interpolated chords forward to verify the selected integer millivolt
and to reject its predecessor.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_v2.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_v2.py --freeze-sha256 <recorded-pin>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-switch-latency-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-switch-latency-verification.json)
