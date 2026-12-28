# Continuous Hakadi refit at matched charge alignment

The previous result checked the continuous residual of sparse-fit
witnesses. This study refits over the full 0.15–1.20 Ah interval.
Within each pulse window, a specimen's translation is held at its
archived common-gain value for all competing fits.

Let `F(q)` be the measured 1C minus 2C voltage difference and
`P(q)` the product of interpolated pulse resistance and 2C minus
1C current. The affine background and gain give the model
`offset + slope * (q-q0) + gain * P(q)`.
For every selected triple of charges, subtract the line through
the first and third residual from the middle residual. The affine
background cancels. Half of the absolute contrast is a lower bound
on the maximum absolute voltage residual. The finite-support
solver uses both signs and the zero bound. A convex combination
of one or two active lower lines certifies the gain-independent
lower bound.

At a feasible gain and affine background the entire piecewise
quadratic residual is checked. Its endpoints and vertices give a
continuous upper bound. The next finite support adds a point at
the worst residual per specimen, or a nearby fixed subdivision
point for a stationary point. Each certificate remains valid
independently of whether the refinement reaches its width target.

The common-gain objective is the greatest increase over the two
separate continuous optima. Subtract each separate upper bound
to certify the common lower endpoint and each separate lower
bound to compute the common witness's upper endpoint. The audit
reconstructs the literal source curves, checks the lower duals
without running the optimizer, and checks all final witnesses
with the previous study's independent midpoint/vertex calculation.

The results concern these two archived cells, fixed translations
and interpolation. Run `run_refit.py seal`, then `capture`
with the printed `--freeze-sha256`. For `replay` and `audit`,
also supply `--study-sha256`.
