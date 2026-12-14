# String count at a common post-2C charge coordinate

The [cycle-origin bounds](../hakadi-charge-2c-cycle-origin-v1/README.md)
exclude equal cumulative charge at the 83-string recharge
windows when the two observed discharges define the origin.
This successor seeks the minimum count under equal nominal
net charge from those same origins.

On each trace, add the signed discharge-to-recharge prefix
to the observed cumulative recharge charge. This coordinate
is strictly increasing on recharge. The intersection of two
intervals of this coordinate is necessary for compatible
starts. A sorted interval sweep visits all such pair boxes
at either cap. Upper Bernstein power bounds and the quarter
current intervals discard boxes. Refinement retains an
upper bound on the best pair power and a lower bound from
a witness. Dividing the fixed terminal floor including
reserve by these bounds yields an integer count bracket.

To certify a witness, select a common charge within the
overlap and bisect both inverse starts. Both inverse roots
exist by continuity and are unique by positive current.
Bound power and quarter current on the full inverse
brackets so the proof covers the exact roots. The nominal
timing and phase integral define the common coordinate.
The sensor bias corners apply to the window power, voltage
and current constraints. A separate outer test at one
count below the nominal minimum widens the start-charge
intervals using the previous phase-transition and bias
sensitivities. Surviving boxes leave that wider-origin
exclusion open.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-aligned-count`
with the freeze and study hashes. The alternate integration
verifies the prefix coordinates, voltage bounds, inverse
brackets and power enclosures against the literal records.
This screen couples one start coordinate. The synchronized
series path and the mapping to stored or AC-deliverable
energy require separate evidence.
