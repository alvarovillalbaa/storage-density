# Complete voltage-eligible screen for a common charge origin

The [bounded aligned-count study](../hakadi-charge-2c-aligned-count-v1/README.md)
excludes counts through 128 at the two selected caps. This
successor removes the arbitrary count ceiling. It covers
every voltage-eligible ten-second start and links the
two sets of starts by equal nominal net charge from the
first observed 2C discharge samples.

The first pass discards pairs whose full-window mean
current intervals cannot satisfy the quarter tolerance.
The full-window mean is the average of the four quarters,
so a difference larger than the tolerance is sufficient
to exclude the pair. For the other pairs split at all
quarter knots. Retain the boxes with a common charge
and compatible quarter-current intervals. No terminal
power floor filters this outer cover.

If the cover is empty, the current conditions fail at
every power and hence at every finite count. Otherwise,
compute a uniform positive pair-power bound using every
eligible piece and use it to derive a complete count
ceiling for the existing aligned-count solver. The
ceiling is a proof device for covering the model's
positive-power cases.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-aligned-complete`
with the freeze and study hashes. The literal audit
reconstructs the interval sweep and exact prefix coordinates
from the pinned source. A common origin changed by actual
sensor errors or by differing first states remains a
separate hypothesis.
