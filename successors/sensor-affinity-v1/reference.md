# Exact affine compatibility of the two literal voltage channels

Each trace has finite pairs (xi,yi) from the accepted thermal table. We minimize
E(a,b)=max_i|yi-a xi-b| over all real gains and offsets. Negative gains remain
allowed. Predictor values are held at their literal recorded values: E is a
vertical target residual, not a symmetric sensor uncertainty or calibrated error.

For fixed a, define U=max_i(yi-a xi), L=min_i(yi-a xi). The best offset is
(U+L)/2 and the error is (U-L)/2. Width is convex and piecewise linear in a.
If x varies, width grows without bound in either slope direction. A minimum
therefore occurs at a breakpoint, or at the endpoint of a flat minimum segment.
Its breakpoints are slopes of nonvertical supporting hull edges. A monotone
chain and exact candidate comparison find one minimizer. If every x is equal,
a=0 and a centered y range suffice. Dyadic integer scaling changes no objective.

The audit does not need that optimizer to be correct. For signed weights wi
with sum wi=0, sum wi xi=0 and sum|wi|<=1, every real a,b satisfies

```text
sum wi yi = sum wi(yi-a xi-b) <= max_i |yi-a xi-b|.
```

At a minimum, the x intervals of upper and lower active points overlap; this
is the zero-subgradient condition for width. Select one x in their overlap,
represent it as a convex combination of at most two upper and two lower
points, and give those combinations signed masses +1/2 and -1/2. The dual
objective equals (U-L)/2 and proves a global lower matching the full-row upper.
For zero width an empty dual proves the trivial lower zero. The independent
checker verifies all raw rows and every dual equation exactly, so a missed
optimizer candidate cannot produce an admitted false optimum.

These are separate fits to the five complete source labels. No filtering,
pooling, interpolation or electrical clock registration is used. Literal
same-row channel pairing is distinct from verified physical simultaneous
sensing. Four authored voltage budgets ask finite-data compatibility only.
An arbitrary fit gain is not V/W, K/V or a sensor calibration. No fitted offset
is identified as physical drift, and residuals do not identify their cause.

All raw intake/electrical results and source failures remain at their original
paths. Physical calorimetry needs independently supported gains, uncertainty,
clock/cell mapping and thermal transfer evidence. This study supplies none of
those missing physical identifications and does not enter the native pack SDK.
