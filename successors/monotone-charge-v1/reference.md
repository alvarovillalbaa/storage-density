# Charge-curve shape versus dynamic branch complexity

The frozen [parent voltage model](../nasa-voltage-model-v1/reference.md) used
one shared quadratic trend of incremental discharged charge, one measured
initial voltage per record and passive Rint/one-RC current terms. Adding one RC
branch did not improve its first evaluation cells. A later prefix-state study
found that even a future-label scalar optimum leaves substantial residual
voltage error. Neither result identifies the cause. This successor tests a
different trend family without attributing errors to physical chemistry.

## Fixed model and information boundary

At source sample j, incremental charge is the trapezoidal integral of the
measured positive-discharge current since that record's first sample, in Ah.
It is not normalized by observed Capacity, final time, full-record charge,
inferred SOC or health. The predictor sees only time/current and V0. Its future
voltage labels enter scoring only; temperature, source Capacity and cycle-end
labels are excluded from features. The current path is a conditioning input,
so this is not an unknown-load forecast.

Let knots be `k=[0,.25,.5,.75,1,1.25,1.5,1.75] Ah`. For j<7 define
`b_j(q)=min(max(q-k_j,0),k_(j+1)-k_j)` and let
`b_7(q)=max(q-1.75,0)`. The trend drop is `sum(s_j*b_j(q))` with all slopes
`s_j>=0`. It is continuous and monotone nondecreasing as a function of q,
but its segment slopes need not themselves increase. For q<0 the trend drop
is zero. The tail is unbounded, not silently clipped at a known endpoint.
These numerical coordinates and constraints are authored assumptions.

For the RC arm, start z=0 and solve `tau*z'=I-z` with tau fixed at 100 s and
piecewise-linear current. Use the parent's unchanged propagation law. Predict

```
V_hat(t) = V0 - sum(s_j*b_j(q(t))) - R0*(I(t)-I0) - Rp*z(t).
```

The Rint arm omits the last term. R0 and Rp are nonnegative, but none of these
effective coefficients is a physically identified cell resistance. V0 is an
observed terminal voltage, not a measured relaxed OCV. The curve is shared
across training records, preserving their aging history without declaring
a state-of-health reset. No measured temperature dependence is fitted.

Report the source charge range used for fitting and count later scored samples
outside it with a 1e-10 Ah floating-point comparison guard. This is a coordinate
extrapolation diagnostic, not a complete operating-domain check. An all-zero
training feature column has its coefficient fixed to zero and is explicitly
reported as unobserved; this does not identify its physical response.

## Fit and independent numerical check

Fit B0025 only, minimizing the mean of per-record sample MSE, excluding each
first anchored sample. Each complete record has equal weight regardless of
its sample count. All eight slopes and one/two resistances are constrained
nonnegative; the optimization is convex. [SciPy's primary NNLS documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.nnls.html)
describes this objective and its KKT characterization. SciPy is not imported
or installed here; the implementation enumerates at most 1,024 faces.

The primary scales nonzero columns to unit weighted norm, builds a float64 Gram
system using `math.fsum`, solves each face with partial-pivot elimination and
applies registered rank/nonnegativity/KKT guards. Choose lowest directly
recomputed MSE, then lowest mask. Record every face's disposition counts.
Normal equations can amplify conditioning; arithmetic acceptance requires a
separate high-precision fit rather than assuming their stability.

The independent route rebuilds charge and the closed exponential RC response
from exact source binary64 values at Decimal80. It constructs an unscaled Gram
system, uses Gauss-Jordan elimination, enumerates every face and checks convex
KKT conditions. Compare coefficients and objective at frozen tolerances.
This is an approximate high-precision cross-check, not a directed interval or
formal optimality proof. Source decoding, written derivation and library
exponentials remain trusted. Shared observations are not independent experiments.

## Comparison and limits

After exclusive fit and fit-audit hashes, score all 112 discharges of the four
already exposed cells with both new models and both frozen parent models.
Report equal-record macro MSE/RMSE, maximum voltage error, mean error and
sample-linear terminal-energy error. No model is selected using these scores.
B0025 is in-sample; all other cells are exposed cross-cell comparisons.

The inherited exploratory 10% RMSE reduction target is applied separately
to B0027 and B0028 for monotone-RC versus frozen quadratic-RC. It cannot create
a fresh confirmatory result. The inherited 50 mV macro RMSE, 150 mV maximum
voltage error and 1% maximum terminal-energy error are separate diagnostics.
Passing one cannot clear another. All records and failures remain visible;
no chemistry superiority, thermal/life model, pack validity, parameter
uncertainty interval, operating authority or new measurement follows.
