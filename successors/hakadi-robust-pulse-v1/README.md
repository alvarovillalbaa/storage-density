# A single Hakadi voltage fit across charge alignment

The nominal charge is q and the translated absolute charge is
x = q + s. The fit is an affine function of q plus nonnegative
gain times R(q) times the measured current difference I(x).
The response is the recorded 1C minus 2C voltage F(x). One fit
per cell and pulse window must serve every q and s in the
registered ranges.

At any fixed x, the residual is affine in q within each pulse
segment. Its maximum magnitude occurs at an endpoint of the
intersection of that segment with the admitted band around x.
Thus each constant-q face at a pulse knot or nominal endpoint
and each sloped face x = q ± 0.05 Ah suffices. On a constant-q
face the residual is piecewise linear in x. On a sloped face it
is piecewise quadratic in q. Checking source knots and the
interior quadratic extrema certifies the continuous maximum.

A finite support yields a lower certificate. Two observations
at the same nominal charge or a chord contrast on three distinct
charges cancel the affine background. In each sign the
coefficients have unit total absolute weight. A convex
combination with nonnegative slope in the gain gives a uniform
lower bound over all nonnegative gains. Optimizing these exact
finite contrasts proposes the next whole-domain fit.

The two extreme shifts and the inherited worst zero-gain shift
supply lower bounds for the worst refit across the full domain.
The robust fit and the inherited per-shift zero-gain upper bound
give valid upper bounds because both models are admissible when
all coefficients may be refitted separately at each shift.

Run the entry point with `seal`, then `capture` with the printed
freeze digest. Pass the study digest too for `replay` and `audit`.
