# Does the measured pulse shape help after an affine background?

The previous constant-offset fit preferred zero gain over every
positive gain across the registered shifts. This study allows
one free affine background in extracted charge per cell. It
tests whether the current-scaled pulse shape improves the fit
beyond that background on the same eight 1C–2C anchor differences.
[Previous result](../../docs/results/2026/12-02/hakadi-pulse-gain-findings.md) ·
[Published measurement source](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

For anchor charge \(q\) and shared translation \(s\), the fit is
\(D(q+s)=a+b(q-q_0)+gP(q,s)+e(q)\). Here \(D\) is the recorded
1C minus 2C voltage, \(P\) is the pulse voltage-to-current ratio
at \(q\) times the recorded 2C minus 1C current at \(q+s\), and
\(q_0\) is 0.15 Ah. The maximum absolute residual is minimized
over \(a,b,s\) with gain fixed to zero, fixed to one, or free
and nonnegative. The zero-gain baseline is shared between
the early and end pulse windows.

At three ordered anchors, subtract the endpoint interpolation
from the middle value. Both signs of half the resulting contrast
are lower bounds on the maximum residual. These bounds are
sufficient at a fixed shift and gain. The lower convex and upper
concave hulls of the corrected values certify the minimum width
between parallel lines. A positive maximum gap occurs at a
vertex of one hull and against an edge of the other, giving
exactly one of the tested three-anchor contrasts. Equivalently,
intersecting all two-anchor slope intervals constructs the
attaining slope. Centering the resulting intercept extrema gives
an attaining constant.

Each contrast is affine in gain at a fixed shift. For a shift
interval, the signed sums of separate exact anchor ranges give
a lower line valid for every nonnegative gain. A line or a
convex combination of two lines certifies the relaxed minimum.
Bisect the lowest interval until the registered precision or
budget is reached. The independent audit reconstructs the source
grids, checks each lower certificate and evaluates the attaining
point directly against the two static traces.

The regressions are exploratory fits to two already studied
specimens. Initial charge calibration, pulse recovery physics,
temperature dependence and transfer to other specimens or packs
remain open.
