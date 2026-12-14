# Conditional interval proof

Let a be a source time normalized by its printed window duration, with 0 <= a <= 1.
For a selected positive normalized mass c, define

    r(a,x) = (exp((1-a)x)-1)/(exp(x)-1), x > 0,
    g_i(x) = b_i + c*r(a_i,x).

The fixed remainder b includes every other normalized mode and the offset.
For 0 < a < 1, the logarithmic derivative of r is

    [(1-a)x/(1-exp(-(1-a)x)) - x/(1-exp(-x))]/x < 0.

Here h(z)=z/(1-exp(-z)) increases for z>0, since its derivative has numerator
1-(1+z)exp(-z)>0. At a=0 and a=1 the predictions are constant in x. The limits
are r(a,0)=1-a and r(a,infinity)=0 for a>0 (1 at a=0).

Each source error corridor imposes an interval in x. Their intersection is an
interval. If two endpoint prediction vectors are feasible, every intermediate
positive x is feasible. This also holds with a compatible zero or infinite
closure endpoint: all intermediate finite positive rates are admitted, without
admitting the closure itself as a finite mode. Thus a compatible infinite endpoint
proves a mathematical fast-rate ambiguity at fixed normalized coefficients.

At a finite lower outer point, one prediction strictly above the upper corridor
excludes every smaller x. At an upper outer point, one prediction strictly below
the lower corridor excludes every larger x. A finite boundary is therefore only
enclosed between an inner feasible point and an outer excluded point. The
recorded relative gap is numerical, not a confidence interval. If a limiting
certificate or boundary cannot be decided, the known feasible current point and
domain endpoint remain conservative bounds and the side stays unresolved.

The accepted parent intervals [Plo,Phi] enclose the complete current witness.
Given a selected-mode interval [rlo,rhi], interval subtraction gives

    b_i in [Plo-c*rhi, Phi-c*rlo].

This is conservative despite correlated terms. New endpoints add independent
ratio intervals to that fixed remainder and round global errors upward on the
2^-40 V grid. Directional margins are rounded downward. The second auditor uses
a separate positive-series exponential bound and checks every retained source
point for every endpoint and every outer exclusion point. The parent enclosures
are accepted pinned proof, not newly globally verified predictions.

The dimensionless rate x corresponds mathematically to tau=T/x. Changing x while
fixing normalized c also changes original A=c/(1-exp(-x)) and the original free
asymptote. These profiles are conditional on this representation. They are not
physical fixed-amplitude intervals, independent coordinate boxes, global refit
exclusions, calibration uncertainties, continuous-time error bounds or forecasts.
Only the printed source points enter the error corridor.
