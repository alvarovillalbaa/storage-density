# Scalar gain from pulse response to sustained voltage sag

The [parent study](../hakadi-pulse-transfer-v1/README.md) compares the
sustained 1C-minus-2C voltage difference with the measured pulse response
times the 2C-minus-1C current difference. It fits one constant offset per
cell. This study also fits an unconstrained-in-size nonnegative scalar
gain on the pulse contribution. It retains recorded current for charge
integration, both pulse windows, eight charge anchors, and one shared
static charge translation of up to ±50 mAh per cell. Data come from the
[published Hakadi bench measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650).

For anchor i and shared shift s, let y[i] be the measured sustained voltage
difference and x[i] the product of measured current difference and pulse
response. At gain g the raw mismatch is y[i] − g x[i]. Its best constant
offset is the midpoint between its extremes. Twice the remaining maximum
error is the maximum ordered pair contrast
`y[i] − y[j] + g (x[j] − x[i])`.

On a closed shift interval, the simultaneous 1C–2C differences are
piecewise linear and their extrema occur at the endpoints or at a knot
on either trace. A lower intercept and slope for each ordered pair
produce a lower contrast for every nonnegative gain. The maximum of
these lower affine contrasts, including the zero contrast, is convex.
Its exact minimum occurs at zero gain or at the first change from
negative to nonnegative slope. For a lower certificate, one active line
with nonnegative slope at zero gain suffices. At positive gain, one
horizontal line or a convex combination of two active lines with zero
total slope suffices. This eliminates the need for an upper gain cap.

Bisect the shift interval with the lowest surviving bound. At each
sampled shift, minimize the original contrasts exactly to obtain an
attaining upper bound. An independent audit reads the archived values
and checks interval extrema, line weights, and fitted residuals. The
study reports a deterministic descriptive fit to the two traces at the
registered anchors. Physical separation of ohmic, transport, thermal,
and charge-history effects would require additional measurements.
