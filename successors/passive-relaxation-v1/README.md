# Positive-mode relaxation: shape consistency and finite-window limits

The [protocol](protocol.json), [inputs](inputs.json) and [derivation](reference.md)
define an exposed-data extension of the [finite-rest study](../ocv-relaxation-v1/README.md).
It finds the exact minimum uniform error needed for a decreasing convex
interpolant in all 18 traces and three windows. Such shape is necessary for
nonnegative RC relaxation amplitudes, but not sufficient for an RC realization.

Independent decimal parsing and primal/dual certificates verify optimality
without importing the primary hull algorithm. Twenty-seven authored slow-mode
controls illustrate finite-window sensitivity of the unknown asymptote; they
are not source-trace fits or physical time constants.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Source bodies remain in the parent stage with their attribution/license and
exact Git identities. No primary measurements, untouched holdout, fitted circuit,
equilibrium voltage, intrinsic hysteresis, pack prediction or physical validation
is claimed. First outputs are exclusive and frozen science requires a successor.
