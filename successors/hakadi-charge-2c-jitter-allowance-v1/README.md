# Minimum opening-charge allowance at fixed timing margins

This successor minimizes the magnitude of one signed opening-charge
correction for a prescribed start-error radius. It uses the two archived
post-2C 10 s recharge phases, 83 two-cell parallel strings and the same
independent start shifts, fixed quarter-current test and static bias
enclosures as the preceding study. It tests 4.0600 V at 1.1 ms and
4.0760 V over the registered timing radii, including the 15.7 ms and
15.8 ms boundary at 150 mAh. Each case tests the fixed TalTech terminal
power and the same target plus a 1 W reserve.

A fixed correction must lie in the intersection of the correction
intervals across every pair of actual starts. Monotonicity of the
inherited charge interval endpoints gives that intersection from the
two extreme start pairs. For a box of nominal starts, the least
restrictive correction interval supplies a lower bound on the magnitude
of every admissible correction. Exact current range and piecewise cubic
power bounds remove infeasible boxes. The remaining queue is ordered by
the smallest possible opening allowance on the 0.001 mAh grid. A fixed
pair of starts supplies an upper bound. Adjacent grid bounds establish
the minimum on that grid. Any unresolved box leaves an explicit bracket.

The base-power exclusion also excludes the stricter power target.
When a base-power witness clears the reserve, both targets share the
same minimum allowance bracket. Literal replay independently recomputes
the trace integrals, waveform extrema and cubic power control points.
The archived traces support a model comparison. Actual state alignment,
clock stability and synchronous physical series recharge require separate
measurements.
