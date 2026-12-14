# Refined bounds for a common Hakadi pulse gain

This successor refines the separate and shared shift covers from the verified affine and common-gain studies. Each cell retains its own shift and affine voltage background. The penalty for a common gain is the worst increase above the two exact cellwise optima, with a separate calculation for each frozen pulse response window.

For each signed triple of anchors, the affine background cancels. Its contrast is an intercept plus a slope times the nonnegative gain. The archived relaxation bounds each anchor independently. In sufficiently narrow intervals, this successor tightens active constraints by evaluating the intercept and slope at the union of the three shifted breakpoint grids and both interval endpoints. Both functions are piecewise linear in the same shift. Their separate minima therefore give a uniform lower line for every nonnegative gain. A convex combination of at most two such lines certifies each leaf.

The shared lower bound subtracts the refined upper endpoint of each separate optimum. The evaluated shared witness subtracts the refined lower endpoints to give an upper bound. The search starts from the archived covers and witnesses and bisects the weakest remaining leaf, alternating shift axes for shared rectangles. This is a numerical refinement on the original specimens and charge anchors.

Run `run_refinement.py seal` once before capture. The `capture` action requires the printed freeze digest. The `replay` and `audit` actions also require the printed study digest. The audit reconstructs the literal source curves and checks the full covers, dual terms and attained residuals without rerunning the optimizer.
