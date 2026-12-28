# Complete alignment with uncertain preceding charge

The [complete nominal screen](../hakadi-charge-2c-aligned-complete-v1/README.md)
excludes all finite counts under equal nominal net charge
from the observed 2C discharges. This successor widens
those charge coordinates using the prior static current
bias allowance and the [±4 A transition sensitivity](../hakadi-charge-2c-cycle-origin-v1/README.md).

Sweep all voltage-eligible ten-second starts. Each start
has an interval of attainable net charge. Positive recharge
current makes the interval endpoints monotone with the
start time. Discard boxes when charge intervals, whole
current or quarter-current intervals exclude the required
match. The whole-window filter first uses outward-rounded
microamp bounds, followed by exact rational comparisons.
Subdivide the remaining boxes in order of upper-bounded
power. Convert the final power enclosure to a count bracket
using the fixed terminal requirement plus 1 W.

A witness takes a shared charge in the overlap at two exact
start times. Within the sensitivity model the charge range
is attainable because the bounded constant current bias
and each bounded transition charge enter linearly. The
current, voltage and power limits remain guaranteed across
the inherited static bias corners. This evidence concerns
compatibility at one modeled window start. The earlier
history, true channel offsets and common series current in
a connected pack require separate measurements.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-widened-alignment`
with the freeze and study hashes. The literal audit
reconstructs the prefix current, window power and voltage
enclosures by the alternate exact integration path.
