# Instantaneous current gap after quarter-current matching

The [calibration sensitivity](../hakadi-charge-bias-limit-v1/README.md)
qualified archive windows using mean current over each
2.5-second quarter. This successor minimizes the peak
instantaneous current difference within those feasible
sets, after aligning the separate records at the start
of each ten-second window.

At given starts, the difference is piecewise linear
between the relative timestamps of either cell. Its
peak absolute value occurs at one of those timestamps
or at a window endpoint. The lower bound across a pair
of start pieces uses intervals for the shifted current
at fixed elapsed times, with additional bounds at a
native knot preserved by every window in a piece.

The study keeps the 1 W reserve and the 100 µA quarter
limit under ±50 µV of voltage bias and ±10 µA of
independent current bias per cell. Bounds describe the
aligned archive interpolation.
