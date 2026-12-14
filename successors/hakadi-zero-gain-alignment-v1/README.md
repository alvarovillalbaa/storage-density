# Zero-gain continuous fits under charge translation

The zero-gain model fits an affine background to the archived 1C
minus 2C voltage difference. Absolute charge is `x=q+s`, with
nominal charge `q` between 0.15 and 1.20 Ah and translation `s`
between −50 and +50 mAh.

In the first comparison, refit the affine background independently
for every shift. Moving the origin of the charge coordinate only
changes the intercept, so this is affine approximation over a
moving absolute-charge window. For any interval of shifts, the
common intersection of its windows gives a lower bound and their
union gives an upper bound on the refitted error. A dyadic cover
and exact single-shift witnesses bound the best and worst errors.

In the second comparison, choose one affine background in nominal
charge that serves every shift. At given absolute charge, the
allowable nominal charges form an interval. Within a linear piece
of the measured voltage difference, the residual is affine in
absolute and nominal charge. Its extrema occur at the vertices
formed by the source knots and the changes in the active nominal
endpoints. Both nominal endpoints at each such vertex suffice.

A fitted slope minimizes half the vertical width between the
upper and lower hulls after subtracting that slope. This convex
piecewise-linear width has a minimum at a hull-edge slope. The
best affine line is midway between the extreme residuals. Every
upper witness is checked on the complete source support. A lower
certificate uses either two points of different voltage at the
same nominal charge, or three points whose signed chord contrast
cancels the affine background. These checks do not need an
optimizer.

Run `run_alignment_envelope.py seal`, then use the printed
freeze digest for `capture`. Use both the freeze and study
digests for `replay` and `audit`.
