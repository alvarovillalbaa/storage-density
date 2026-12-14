# Moving-average Hakadi current gap

The [instantaneous study](../hakadi-charge-instantaneous-gap-v1/README.md)
found peak current differences above 9 mA even where
all four fixed-quarter means agree within 100 µA. This
successor uses moving averages of 1 and 2.5 seconds.
Each average is placed at every possible relative time
within the ten-second window. The existing quarter test
and 1 W reserve stay in force.

At given starts, the moving mean difference is quadratic
between timestamps where either end of either averaging
window crosses a recorded knot. Endpoints and stationary
points give its exact peak. Exact current ranges bound
the minimum achievable peak across pairs of start pieces.
The audit obtains extrema from direct charge integration.

The results refer to the same independently recorded windows,
ideal elapsed-time alignment and fixed uncertainty bounds.
