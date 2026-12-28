# Recharge progress at high-power post-2C windows

The [timing and sensor-lag certificate](../hakadi-charge-2c-channel-lag-v1/README.md)
finds compatible ten-second windows in independently recorded
post-2C recharges at 83 strings. This successor locates every
potential qualifying start on the archive's time, cumulative
charge and cumulative terminal input-work coordinates. It also
locates the previous attaining pair on those coordinates.

A robust pair must qualify at zero start error and zero
intra-trace voltage lag, since those corners belong to the
uncertainty set. Partition eligible starts at native, half-
and quarter-window knots. Discard boxes when the full-window
voltage cap, static lower voltage and current power corner,
or static worst-case quarter-current difference cannot hold.
Keep an outer cover of the other boxes. Current and terminal
power are positive, so each surviving box projects monotonically
onto the integrated coordinates. Preserve paired bounds when
computing the difference of the two cumulative charges.

The common-origin hypothesis requires equal cumulative
ampere-hours in a series pair since the respective first
recorded recharge samples. Each charge interval includes
both current bias corners. A positive mismatch lower bound
excludes that hypothesis even in the outer cover. A zero
lower bound leaves the hypothesis unresolved. An outer
cover can include starts that fail a finer compatibility
test. Source work is integrated with nominal channel
alignment. Transferring those coordinates to connected-pack
SOC and deliverable stock requires an origin and loss model.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-progress`
with the freeze and study hashes. The audit reconstructs
the cover from the literal source parser, alternate exact
integration, and opposite sweep order.
