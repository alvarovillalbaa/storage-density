# Hakadi window start-time uncertainty

The study reuses the three count and voltage-cap cases from the
[duration-grid successor](../hakadi-charge-rolling-span-v1/README.md).
It asks whether nominal starts exist whose 10 s windows remain feasible at
every independent start offset within a shared radius. Both windows retain
their full duration. All four corresponding 2.5 s quarter averages must
match within 100 µA with independent static current biases of ±10 µA.
The cap applies to every instant after ±50 µV voltage bias, and total mean
charging power must still cover the TalTech terminal requirement plus 1 W.

The voltage-safe starts form a union of closed intervals. Eroding each
component keeps all allowed offsets in that union. On each shifted
current-sample segment, the quarter mean is a quadratic. Endpoints and
interior stationary points give exact extrema. The Cartesian product of the
two shifted start intervals gives the worst quarter gap and permits the two
per-cell power minima to be added. Biases for these tests are already
accounted for by the translated cap, the remaining 80 µA budget, and the
downward-shifted power traces.

For exclusion, each pair of nominal start intervals is tested at fixed
offsets and, where available, on shifted starts common to the entire
interval. Each tested offset supplies a necessary current condition and an
upper bound on the worst-case power. Boxes that survive are subdivided.
For a witness, cubic Bernstein controls bound each per-cell power minimum
from below over every offset. Bounds split at all native and window-shifted
sample knots. Feasibility is nested in radius, so the grid search preserves
an attained lower bound and an excluded upper bound or records attainment
at the search ceiling. An exhausted subdivision budget leaves the bracket
open. The audit reconstructs the cubic controls from exact quadrature at
four points and checks voltage peaks directly on the source segments.

Replay with the pinned freeze and study hashes using
`tools/verify_hakadi_quarter_exact.py --start-jitter` from the repository root.
The archive interpolation supports a numerical sensitivity at 0.1 ms grid
spacing. Timing calibration and a common-current pack experiment remain
separate empirical questions.
