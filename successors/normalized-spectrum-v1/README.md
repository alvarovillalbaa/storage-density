# Endpoint-normalized positive-spectrum certificates

Last updated: 2026-11-20

This successor retains all eighteen whole-trace 1 mV roles, accepts the eight
already closed parent certificates and targets every ten unresolved roles.
Endpoint normalization admits fast/slow candidate discovery while every new
positive witness is converted to strictly finite positive rates and checked at
every source point. Global rate covers certify exclusions. Exact boundary
nonattainment is kept separate from a strict positive-gap exclusion.

Read [protocol](protocol.json), [derivation](reference.md), [source review](source-review.json),
[source binding](source-binding.json), [freeze](freeze.json),
[report](results/study.json), [audit](results/audit.json) and
[findings](../../docs/results/2026/11-20/normalized-spectrum-findings.md).

```sh
python3 -B -m unittest discover -s successors/normalized-spectrum-v1/tests/unit
python3 -B successors/normalized-spectrum-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/normalized-spectrum-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Replay recomputes certificates from captured proposals. Floating discovery is
not rerun or claimed cross-runtime identical/global. Computational fits and
exclusions concern a declared positive-mixture class, not physical passivity,
RC parameters, calibrated 1 mV accuracy, equilibrium or pack behavior. All prior
source/metrology limits, failures and outcomes remain unchanged.
