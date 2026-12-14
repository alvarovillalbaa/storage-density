# EN-02 binary global interval bounds v2

This successor asks whether sharper bounds and fair domain traversal close the
global supporting-plane question left indeterminate by
[v1](../binary-global-v1/README.md). All six parent outcomes, solutions and source
conditions are exposed. There is no new physical observation or independent
holdout. All previous code, protocols and first outcomes remain immutable.

Read [protocol.json](protocol.json), [deviation.json](deviation.json),
[reference.md](reference.md) and [source-contract.json](source-contract.json).
Eleven local files are frozen before evaluating the registered fluid cases.
The tolerance, full x/w domain, analytic volume tails, 8,191 visits per case,
depth 40 and 8 MiB report cap remain unchanged. Only bounds, traversal,
validation and serialization change. Source parameters and chemical-potential
planes are retained without fitting.

The new bounds use monotone face reduction and a finite lower entropy curvature
even on cells touching x=0 or 1. Closed analytical derivatives are checked
alongside retained interval AD of a simplified equivalent expression, with an
alternate scalar functional enclosure. Both channels must admit every accepted
leaf. They share the retained Decimal kernel and are not independent interval
libraries. Full coverage plus the analytic tails is required for an epsilon
model certificate; unresolved cells keep the outcome indeterminate. A point
whose two upper bounds are below minus epsilon is retained as a counterexample
to the chosen approximate plane only.

A complete certificate can bound the global model optimality gap of convex
combinations of the two serialized candidate states. It cannot establish exact
coexistence, observed phase amounts, empirical accuracy, physical uncertainty,
reacting equilibrium or installed performance.

Use existing Python 3.11/3.12 runtimes with `-B`. Run the T1/T2 checks with
`python -B -m unittest discover -s tests/unit`. `study.py` has exclusive `seal`,
`capture`, `audit`, `replay` and `audit-replay` actions with externally recorded
SHA-256 values. Progress lines on stderr do not enter scientific output bytes.
The compact output encoding stays inside the original report cap; first
outputs are never overwritten. No environment or dependency installation,
source export, publication or physical operating authority is implied.
