# EN-02 binary model phase-composition enclosures v1

This successor asks whether the six exposed PR cases admit a unique model
equilibrium phase pair inside narrow composition boxes. It builds on the
immutable [global v2 proof](../binary-global-v2/README.md). It does not convert
the older energy tolerance directly into a physical solubility error bar.

Read [protocol.json](protocol.json), [reference.md](reference.md),
[deviation.json](deviation.json) and [source-contract.json](source-contract.json).
Eleven local files are frozen before fresh evaluation of registered cases.
Both phases target composition radii at most 0.1% of their retained guide,
with w radii at most 0.001, clipped inside admitted parent neighborhoods.
The exterior must have F>=1e-12. Guides retain their value/gradient intervals;
they are not assumed to be exact stationary points.

Positive parent leaves are reused with explicit provenance. Remaining regions
use anchored, box-constrained quadratic bounds and conservative v2 fallbacks.
Inherited readback and fresh calculations are counted separately. Complete
coverage, strict core convexity, compactness and exact supporting-line
inequalities are all required for the phase-pair conclusion. Failed conditions,
counterexamples and resource exhaustion remain recorded without promotion.

Under the documented variational model and interval/derivation trust boundary,
successful conditions enclose the unique two-phase states and model lever
fractions. Exact coordinates are not reported. The inverse-liquid-composition
proxy freezes every other processing factor. It supplies no physical Henry
uncertainty, original experimental reduction or empirical calibration.

All cases, parent outcomes and source means are exposed. No interaction is
fitted and no observation/holdout is added. H2, reaction, other species,
interfaces, kinetics and installed devices are outside the inference.

Use existing Python 3.11/3.12 with `-B`. T1/T2 checks run with
`python -B -m unittest discover -s tests/unit`. Exclusive `study.py` actions are
`seal`, `capture`, `audit`, `replay` and `audit-replay`, with externally recorded
freeze/output SHA-256 values. Per-case progress on stderr is outside output
bytes. Node and report caps are fixed before outcomes. No installation,
source export, publication or physical operating authority is implied.
