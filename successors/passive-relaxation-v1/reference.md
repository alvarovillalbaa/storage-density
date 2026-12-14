# A shape lower bound and what a finite rest does not determine

The previous [source-point analysis](../ocv-relaxation-v1/reference.md) records
finite endpoints without calling them equilibrium. This study asks a stronger
conditional question while retaining all source curves and their earlier results.
It neither reruns nor changes a measured-voltage predictor or a pack model.

## Conditional positive-mode model

For a zero-current, constant-parameter positive relaxation spectrum write the
oriented voltage as `y(t)=L+sum_k A_k exp(-t/tau_k)`, with `A_k>=0,tau_k>0`.
Set y=V after charge and y=-V after discharge. Then y'<=0 and y''>=0. The
same statements hold for suitably integrable nonnegative spectra. A passive
network alone does not require all initial modal voltages to share one sign;
the positive-amplitude premise is an extra restriction, not a fact established
by the source's conditioning label. Real temperature drift, mixed polarizations,
side reactions and structural change can leave this class.

These two derivative inequalities are necessary, not sufficient, for a
nonnegative exponential spectrum. No completely monotone extension, RC fit,
physical parameter, confidence interval or equilibrium estimate follows from
passing them. Source voltage/clock errors also have no authenticated bounds.
The 0, 0.1 and 1 mV budgets are authored deterministic sensitivities, not
instrument accuracy or a conclusion from displayed decimal precision.

Slow relaxation has independent physical modeling motivations: the
[Kirk, Please and Chapman abstract](https://arxiv.org/abs/2104.12626) describes
active-particle-size heterogeneity as a mechanism that broadens relaxation
timescales in its modeled cells. Only the abstract was inspected here. Its
physical model and parameters are not transferred to these LFP traces.

## Exact global uniform shape approximation

Let (t_i,y_i) be the strictly time-ordered printed points in a selected window.
Let M be their greatest convex nonincreasing minorant. Compute the lower convex
hull from the first point through the first global minimum, then extend it
constantly to the last point. Successive hull slopes increase and are nonpositive;
the piecewise-affine curve is below every source point.

It is greatest because any convex curve below the data lies below the chord
between each adjacent pair of hull source vertices. After the last vertex,
nonincrease bounds it by the earlier minimum. These bounds coincide with M.
This argument uses exact printed times, including their small deviations from
nominal minute coordinates.

For a uniform allowance eta, any candidate f satisfies f_i<=y_i+eta.
Translation equivariance gives `f_i<=M_i+eta`. Together with
`f_i>=y_i-eta`, this requires

```
eta >= eta* = max_i(y_i-M_i)/2.
```

The curve `f*=M+eta*` is convex, nonincreasing and within eta* of every
source value, establishing attainability in this shape class. At a maximum
gap, either `M_i=alpha*y_a+beta*y_b` with nonnegative weights summing to one
and `alpha*t_a+beta*t_b=t_i`, or `M_i=y_a` for an earlier minimum a<=i.
Convexity or nonincrease yields a dual inequality that requires
`2*eta>=y_i-M_i`. The stored primal and dual certificates prove exact optimality.

The audit does not reconstruct the primary hull algorithm. It parses all raw
numbers separately, checks every interpolated value and slope, and verifies
the dual equality with the same eta. Only knots, the critical witness and a
complete fitted-curve digest need storage; no repeated raw-source copies are
necessary. This is numerical/algebraic proof of the stated finite shape problem,
not a proof-assistant session or evidence of a physical relaxation mechanism.

All 18 curves receive full 0..24 h, 12..24 h and 23..24 h windows, using source
ordinals 0,720,1380 through1440. There are 25,938 unique source voltage samples
and40,014 window/sample checks; overlapping windows are not independent samples.
For eta* above an authored budget, no positive-mode model can satisfy that
budget at all the included points. A compatible shape is only a necessary gate;
it does not admit a battery circuit or identify why an incompatible record fails.

## Slow-mode instability of asymptotic inference

Given any curve in the positive-mode class, add

```
delta(t) = c*exp(-t/tau)-c, c>0.
```

This adds a nonnegative mode and changes L to L-c, preserving the class and
the value at the window's start. The asymptote changes by -c. On 0<=t<=T,
the absolute curve difference increases to `c*(1-exp(-T/tau))` and obeys
`c*(1-exp(-T/tau)) <= c*T/tau`. Choosing `tau=c*T/epsilon` therefore keeps
the whole finite-window departure within epsilon while shifting the asymptote
by c. The inequality follows by integrating exp(-x)<=1 over a nonnegative range.

For every fixed finite horizon and positive allowance, the equilibrium functional
is consequently unstable in this unbounded-time-constant model class. An
arbitrary large shift may require unphysical constants or asymptotes; supported
voltage, amplitude and time-constant constraints could restrict it. The
construction is not an exact alias under noiseless continuous observation and
does not establish an alternative fit to any source record. To preserve a
particular data-error allowance, the starting source fit must have enough slack.
No such passive fit or slack is inferred from a convex piecewise-affine fit.

The27authored controls use shifts1/5/10mV,allowances0.01/0.1/1mV and horizons
1/12/24h. Primary reciprocal positive-exp bounds and an independent alternating
negative-exp series enclose the true departure. These are mathematical examples,
not calibrated slow processes, equilibrium error bars or measured hysteresis.

Source conditioning, nominal SOC and two publisher battery labels do not
establish electrode stoichiometry, matched lithium inventory, physical serials
or independent replicates. The original workbook/Header and metrology remain
uninspected. Independent physical source review and justified error/spectrum
constraints are needed before physical OCV/chemical-energy or pack inference.
