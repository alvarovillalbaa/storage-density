# Complete-rest shape and positive-spectrum tests

Last updated: 2026-11-21

The source is the accepted electrical cohort of Thenaisie, Ahmad and Lee,
[NMC811/graphite GITT data](https://data.mendeley.com/datasets/98thdkgp8z/1),
DOI10.17632/98thdkgp8z.1. The publisher describes a 1 Ah pouch cell, 20°C,
1C discharge pulses and varied rests. Those descriptions do not authenticate
physical serial, polarity, clock alignment or metrology. The prior recovery
preserves the complete five-member electrical cohort and its transport limits.
No source acquisition or physical measurement is performed here.

## A conditional model class

For an authored orientation s in {+1,-1}, put z=sV and consider
z(t)=U-sum A_k exp(-r_k*t), with A_k>=0 and r_k>0. Then z is nondecreasing
and concave. Finite nonnegative spectra obey the same shape inequalities.
This is an ideal constant-parameter, zero-current, isothermal premise.
Electrical passivity alone does not force all initial modal amplitudes to have
one sign. Mixed polarizations, temperature drift, residual current and changing
parameters can leave this family. Source current sign is not used to authenticate
physical polarity; both orientations are retained as mathematical roles.

## An exact finite-sample shape distance

For strictly ordered samples (t_i,z_i), construct their nondecreasing concave
majorant H by the upper concave hull through the first global maximum, followed
by a constant tail. Each increasing hull segment joins source points. Its
successive slopes are nonnegative and nonincreasing. Before that maximum, every
concave majorant is above each hull chord; after it, nondecrease keeps it above
the earlier maximum. Hence H is the least such majorant at the samples.

If a nondecreasing concave f lies within epsilon of every z_i, then f+epsilon
is a majorant. Thus z_i-epsilon<=f_i and H_i<=f_i+epsilon imply

```
epsilon >= epsilon* = max_i(H_i-z_i)/2.
f* = H-epsilon* attains this bound at every sample.
```

The sparse source knots, constant-tail index and critical chord or monotonicity
witness certify both sides. The audit checks the full pointwise primal bounds,
every slope and the exact matching dual equality. It does not reconstruct the
primary hull algorithm. This reuses the finite shape mathematics documented in
the older [LFP study](../passive-relaxation-v1/reference.md), with a separately
registered complete NMC rest cohort and both orientations. No mathematical
novelty or independent specimen confirmation is claimed.

## Exact local spectrum closure

For four equally spaced times, set y=-z. The three drops are
d_n=y_n-y_(n+1)=sum A_k exp(-r_k*t)*(1-q_k)*q_k^n, q_k=exp(-r_k*h) in (0,1).
Their larger closed [0,1] degree-two moment cone obeys
d0>=0, d1>=d2>=0 and d0*d2>=d1^2. For d1,d2>0 it is represented by atoms
at 0 and d2/d1 with masses d0-d1^2/d2 and d1^2/d2. Endpoint atoms need not
correspond to finite positive physical rates.

The unchanged [exact quartet solver](../quartet-moment-v1/reference.md) decides
intersection of four voltage boxes with that cone. It clips two polygons and
maximizes a concave quadratic, including degenerate polygons. The distinct audit
enumerates half-plane intersections and stationary points. We reuse the pinned
feasible()/decide() functions, with integer inputs formed by the exact LCM of
every binary64 voltage denominator and the budget denominators. This is an
arithmetic coordinate change, not instrument resolution. The original earlier
normalization refusal and its correction remain in place.

Every contained start is retained for source-index strides 1,10,60. These are
index strides, not asserted seconds. Only exact equality of the three actual
time gaps admits the moment test. Unequal-clock candidates have mask -1; no
snapping or interpolation occurs. Other masks carry one refutation bit for
each of the four fixed budgets. Local spectra may differ across quartets and
shared voltage boxes; compatible closures do not prove a global spectrum.

A shape-compatible example z=(0,2,3,3) at unit times has increasing concave
shape but drops d=(2,1,0), violating d0*d2>=d1^2. This shows why the local
spectrum test can add information. Any null incremental result on the measured
cohort is retained. No finite time-constant dictionary is substituted.

All rest samples are included from the first through last recorded rest point.
The physical switch is only bracketed by earlier samples. The 0,0.1,1,10 mV
allowances are authored sensitivity budgets; they are not calibrated sensor
uncertainty or confidence coverage. A shape optimum supplies no R0, RC fit,
diffusion coefficient, equilibrium voltage, chemistry ranking or pack model.
