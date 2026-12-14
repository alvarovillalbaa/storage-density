# Anchored initial state, conditional identification and prefix prediction

Use the inherited [fixed voltage proxy](../nasa-voltage-model-v1/reference.md).
Its RC equation is the conventional first-order drop equation, also documented
in the primary [PyBaMM RC implementation](https://docs.pybamm.org/en/v25.12.0/_modules/pybamm/models/submodels/equivalent_circuit_elements/rc_element.html).
This study's anchoring, fitting and interpretation below are our derivation;
that documentation does not validate these cells or effective parameters.

Let p(t) be the positive RC voltage drop and let p0 be its signed initial value.
With known current i and the parent's zero-start forced state z_f,

```
tau*p' = Rp*i-p
p(t) = Rp*z_f(t) + p0*exp(-t/tau)
V(t) = U0 + a1*q(t) + a2*q(t)^2 - R0*i(t) - p(t).
```

The initial measured terminal voltage supplies
`V0=U0-R0*i0-p0`. Eliminating U0 therefore gives

```
V(t;p0) = V_zero(t) + p0*g(t)
g(t) = 1-exp(-t/tau),  g(0)=0.
```

Time t is elapsed from the first original timestamp. Adding only a decaying
voltage term while keeping the same U0 would change the initial anchor. The
gain form above keeps V0 and simultaneously shifts the inferred source level.
A single initial terminal voltage cannot separately determine U0 and p0.
For nonzero elapsed times, the fixed trend and tau allow a unique scalar least
squares projection whenever sum(g^2)>0. This is conditional algebraic uniqueness,
not physical identification: trend, resistance, sensor and model errors may be
absorbed into the same scalar. Absolute OCV/SOC and authentic earlier charge/rest
history remain unavailable. A nonzero p0 estimate is not a measured polarization.

## Prefix-only estimates and common suffix

For each fixed cutoff T in {30,100,300} s, use exactly original nonanchor
observations with 0<t<=T. Require at least two distinct prefix timestamps. No
voltage interpolation at the cutoff or source-Capacity feature is introduced.
With residual r_j=V_observed,j-V_zero,j, the two estimates are

```
p_prefix = sum(g_j*r_j)/sum(g_j^2)
b_prefix = mean(r_j).
```

The initial-state forecast is `V_zero+p_prefix*g`. The generic bias forecast
is `V_zero+b_prefix`, applied only to scored later samples; it is not represented
as a circuit path preserving the original t=0 anchor. Both estimates use the
same permitted observations and one free scalar. The prefix fitter receives
only prefix triples (elapsed time,gain,residual) and rejects future observations.
Model paths receive current/time and V0 only, never the full voltage array.

All primary scores use the same original samples t>300 s for every cutoff.
Rint and zero-state oneRC are scored on that identical set. Thus different
prefix scores do not silently change the evaluation window. Later measured
current remains a conditioning input, as in the parent; future voltage is
excluded from prefix fitting. More prefix observations are additional
information, not a free improvement to the original V0-only comparison.

The separate suffix oracle is
`p_oracle=sum_suffix(g*r)/sum_suffix(g^2)`. It intentionally uses future labels
and minimizes squared error within this fixed scalar family on those same
suffix samples. Its SSE cannot exceed either the zero-state SSE or any prefix
scalar SSE. This is an in-sample approximation bound, not attainable predictive
performance, a physical initial-state bound or a population confidence interval.
The oracle is identical across cutoffs within one record; repeated reporting
does not make independent replicates. It need not dominate the different
constant-bias family.

For this fixed family, the real-arithmetic minimum SSE is
`sum(r^2)-sum(g*r)^2/sum(g^2)`. The remaining residual is orthogonal to the
initial-state gain vector. Even the future-label optimum cannot remove that
component by changing only the scalar; this is a model-form approximation
limit on the exposed suffix, not a physical error or population bound.

## Deterministic conditioning sensitivity

If each prefix residual is perturbed by at most epsilon volts, then

```
abs(delta p_prefix) <= epsilon * sum(abs(g))/sum(g^2)
max_suffix abs(delta prediction) <= max_suffix(abs(g)) * abs(delta p_prefix).
```

The dimensionless factors are reported without choosing epsilon or asserting
sensor uncertainty. They concern fixed paths/global parameters and additive
prefix residual perturbations only. Model-form and source uncertainty are not
bounded. The constant-bias estimate has an L-infinity amplification of one.
Since sum(g^2)<=g_max*sum(g), the scalar amplification is at least
`1/g_max >= 1/(1-exp(-T/tau))`. For tau=100 s, the latter lower bound is
approximately 3.8583, 1.5820 and 1.0524 at the three cutoffs. The formula, not
rounded decimal displays, defines the bound. It depends on this anchored scalar
family and says nothing about measured sensor accuracy.

The scalar normal-equation residual and oracle SSE inequalities are numerical
controls, not empirical accuracy gates.

## Numerical and inference boundaries

The primary uses frozen parent nodal predictions, expm1 gains and fsum dot
products. The separate Decimal70 route propagates the forced state with a closed
exponential solution and independently computes all prefix/suffix metrics.
Binary64 source values and executed fitted coefficients enter it exactly as
Decimal.from_float. Source MATLAB traversal and the written model are trusted
shared components. No independent experimental batch or full MATLAB reader is
claimed. Per-cell macro RMSE is sqrt(mean(record MSE)); repeated samples,
cutoffs and cycles are not independent population replicates.

All four cells and their old outcomes were exposed before this question. The
three cutoffs and generic-bias/oracle controls are fixed before new capture;
none is selected from suffix performance. Chronological sample separation is
an algorithmic information boundary, not the primary whole-cell validation
required for physical model claims. No prior fit, time constant, original
voltage hypothesis, continuous-energy result or chemistry/pack SDK is revised.
