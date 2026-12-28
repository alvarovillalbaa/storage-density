# A whole-trace dual for every positive relaxation rate

Last updated: 2026-11-20

Use the [parent source/orientation/dictionary contract](../positive-spectrum-v1/reference.md).
All18exposed LFPcurves and printed clocks remain. The new class is
g(u)=L+integral exp(-lambda*u)mu(dlambda),with L real and finite positive mu
on(0,infinity). This includes arbitrary finite positive sums and continuous
finite mixtures. Positive initial polarizations are an extra premise;
general passivity,mixed signs,physical R/Cparameters and equilibrium are not
characterized. Bernstein's representation is mathematical context,not a
battery identification theorem;Definition1.3 and Theorem1.4 of
[Schilling,Song,Vondracek2010](https://doi.org/10.1515/9783110215311)
were inspected in a [text mirror](https://www.nzdr.ru/data/media/biblio/kolxoz/M/MC/MCat/Schilling%20R.L.%2C%20Song%20R.%2C%20Vondracek%20Z.%20Bernstein%20functions..%20theory%20and%20applications%20%28De%20Gruyter%2C%202010%29%28ISBN%209783110215304%29%28O%29%28328s%29_MCat_.pdf).
We directly prove the finite-measure certificate below,without inferring a
measure from finitely many samples or using a complete-monotonicity converse.

For a signed source vector q with sum q=0 and L1norm<=1,an all-rate inequality
Mq(lambda)=sum_i q_i exp(-lambda*u_i)<=0 implies sum q_i g(u_i)<=0 for every
positive mixture. Finite mu permits the finite sum/integral interchange.
Consequently sum q_i y_i<=eta whenever max_i|g(u_i)-y_i|<=eta. One sparse
certificate constrains a single whole trace;it is not a collection of separate
fits on small windows or a fit to nominally rounded times.

## Normalize the zero-rate singularity

Put T=u_last>0,a_i=u_i/T,x=lambda*T. Since sum q=0,

```
Mq(lambda)=(1-exp(-x))*R(x),
R(x)=sum_i q_i r_ai(x),
r_a(x)=(exp(-a*x)-exp(-x))/(1-exp(-x)).
```

At a=0,1 these ratios equal1,0. For0<a<1,the zero-rate limit is1-a and
the infinite-rate limit is0. Also
r_a(x)=integral_a^1 exp(-v*x)dv / integral_0^1 exp(-v*x)dv.
Differentiating this ratio gives a nonpositive derivative:the uncancelled
double integral has integrand -(v-w)exp(-(v+w)x) on v in[a,1],w in[0,a].
Thus r_a decreases on the entire compactified nonnegative rate domain.
On[a,b],use r_i(a) for positive q and r_i(b) for negative q to bound R above.
The infinite last cell and zero endpoint are part of the proof,not discarded
as numerical tails. Point samples alone do not prove this signed-sum bound.

## Conservative all-rate repair

Let B>=max(0,sup_x R(x)). Add weight-B at the first sample and+B at the last,
then divide all weights by1+2B. The resulting qcert has exact zero sum,
L1norm<=(||q||1+2B)/(1+2B)<=1,and

```
M_qcert(lambda) = [Mq(lambda)-B*(1-exp(-x))]/(1+2B) <= 0.
```

This yields an unrestricted positive-rate error lower bound from any old
normalized seed. Its objective may be negative or weaker than the old shape
bound;all such results remain. An empty old fallback seed remains a zero dual.
The repair need not be the best dual or the smallest possible B.

Initial covers have290cells across x=0,36dyadic octaves from2^-12to2^24,and
infinity. The algorithm refines the largest upper cell,with deterministic ties,
until its nonnegative repair gap is<=2^-20 or1024leaves remain. B rounds upward
to2^-40. Every reached upper is valid even if the gap target is missed.
The ZERO_FLOOR lower witness records B>=0;it does not claim R reaches0.
POINT witnesses use a proved lower evaluation. A bounded endpoint tape retains
every final cell;the auditor does not rerun adaptive discovery.

Primary exp(-z) uses24alternating recurrences after the constant term,a next-term
remainder on reduced z<=1/8 and directed96bit squaring. For z>=64,e>2 gives
[0,2^-64]. Ratios round outward to2^-64. The audit uses a positive48term
exp(+z) series,geometric tail,reciprocal and128bit squaring,with80bit ratio
bounds and cutoff80. It checks every continuum cell,endpoint,witness,repair,
norm and source objective using the separately written Decimal source parser.
Shared ratio monotonicity,Fraction arithmetic and old sources are explicit;
this is not a formal proof checker or an independent physical experiment.

## Whole-window joins and boundaries

All108old seeds become global certificates,including23empty fallbacks.
For each54source windows,the lower is the maximum of zero,the accepted shape
lower and both repaired objectives. The upper is the smaller accepted old
full-point positive-amplitude witness error. These parent primal and shape
proofs are hash-bound and reused,not globally recomputed or called new evidence.
They ensure compatibility only when an explicit admitted finite witness fits.
REFUTED_ALL_POSITIVE_RATES requires lower>budget;upper<=budget gives
POSITIVE_SPECTRUM_WITNESS;otherwise realization is unresolved. No global
minimax closure is assumed merely because both bounds are present.

All0/0.1/1mVbudgets are authored sensitivities,not measured clock/voltage
uncertainty,confidence coverage or physical mechanism tests. Publisher battery
labels are not independently authenticated specimen serials. Conditioning,
current,temperature,workbook/Header and metrology limits remain. No equilibrium,
OCV,chemistry ranking,Wh/kg,pack prediction,prospective validation,hardware or
operating authority follows. The source attribution and CC BY4.0 modification
notice in the parent remain;no new source body or specimen is acquired.
