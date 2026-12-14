# Timing transition between 15.7 and 15.8 ms

This successor narrows the largest independent start-error radius between
15.7 and 15.8 ms for the 83-string recharge comparison. It retains two 10 s
post-2C archive windows, four fixed current quarters, the same source
uncertainty bounds, and one fixed signed opening-charge correction for all
pairs of start shifts. The cap starts at 4.0760 V per cell. The requirement
corners are 149 mAh with the full terminal reserve and 150 mAh with base
power. They bound the continuous allowance and terminal-power rectangle.

Feasibility decreases monotonically as the timing radius increases. The
previous adjacent allowance certificates supply the outer bracket. At each
interior radius the inherited continuous start search brackets the minimum
opening allowance at the two power requirements. Its integer mAh grid can
decide feasibility at both allowance corners. The bisection seeks adjacent
radii on a 0.0001 ms grid. A second pass tightens the allowance bracket at
each final radius with the inherited 0.001 mAh grid.

A tight-corner witness can be used at every cap that admits its exact worst
cell voltage. The higher-cap loose-corner exclusion applies at every lower
cap. This transfers the bracket to a continuous voltage interval whenever
the attaining and excluded radii match at the two requirement corners.
The audit reruns the same search with source integrals and polynomial control
values reconstructed literally. These are bounds under trace interpolation.
The fine numerical grid expresses the resolution of the modeled comparison.
