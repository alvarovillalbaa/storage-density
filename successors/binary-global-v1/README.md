# EN-02 binary global supporting-plane bounds v1

This successor asks whether the six exposed O2/water PR coexistence candidates
from [oxygen-vle-v1](../oxygen-vle-v1/README.md) have an epsilon supporting plane
over every binary composition and every physical molar volume. It does not
replace their frozen finite-grid diagnostics or establish experimental accuracy.

Read [protocol.json](protocol.json), [reference.md](reference.md) and
[source-contract.json](source-contract.json). The ten local files are frozen
before registered-fluid evaluation. Source means, conditions and parent solutions
are exposed. The two source conditions and three interaction cards are reused;
there is no new observation, holdout, fit or experimental validation.

The complete compact-domain partition is checked using two algebraic expressions
and directed 64-digit Decimal intervals. Analytic bounds cover both infinite
volume tails. Acceptance requires every leaf to satisfy both lower bounds at
epsilon = 0.000001 in dimensionless Gibbs/RT. Resource exhaustion is an
indeterminate result. Candidate global optimality gaps are reported only after
complete certification. A tolerance bound does not prove exact coexistence.

The arithmetic, differentiation implementation, PR derivation and Decimal library
are disclosed trusted components; this is not a machine-checked formal proof or
an independent interval-library replication. See the derivation and limits in
[reference.md](reference.md).

Use an existing Python 3.11 or 3.12 runtime with `-B`. Actions in `study.py` are
`seal`, `capture`, `audit`, `replay` and `audit-replay`; supply externally recorded
freeze/study/audit SHA-256 values. First claims and outputs are exclusive writes.
The stdlib development check is `python -B -m unittest discover -s tests/unit`.
There is no provider, package installation, export or hardware authority.
