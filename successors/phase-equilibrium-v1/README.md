# Phase-equilibrium-v1: nonreacting two-phase stationary candidates

EN02 extends the21 exposed [finite lower-G split witnesses](../phase-witness-v1/README.md)
to composition-varying two-phase stationarity. The
[protocol](protocol.json) freezes both solvers, distinct seeds, exact material
readback and finite common-tangent diagnostics before registered calculation.
[Equations and sources](reference.md) distinguish local stationarity from
global phase stability. No source-card registered state is used in development.

The primary route solves fugacity/Rachford–Rice; the independent route directly
minimizes Gibbs in liquid amounts using new second-order Helmholtz derivatives.
No reaction equilibrium is imposed. This remains the same authored PR model
and interaction/pressure assumptions, without measured mixture validation,
globally certified phase equilibrium or device/operating authority.

The source-closed runner requires externally supplied raw freeze/report hashes:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Claims and first outputs are exclusive writes. Capture retains every selected
case and typed failures; frozen code and first outcomes require a successor
version for any correction. See [development evidence](development.json) and
[source contract](source-contract.json). Source export/fresh installation remain
storage-gated. Domain execution uses the standard library and no providers.
