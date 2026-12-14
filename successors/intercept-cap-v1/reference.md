# Why a maximum relaxation time changes extrapolation

The source and orientation are owned by the
[positive-spectrum derivation](../positive-spectrum-v1/reference.md) and
[passive-model derivation](../passive-relaxation-v1/reference.md). Data attribution:
Voicila,Enache,Vilciu,Seritan(2026),[DOI10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82),
[CCBY4.0](https://creativecommons.org/licenses/by/4.0/). Bounds/examples are
derived modifications without endorsement. Existing exact CSV bodies and
their lineage are reused in place;the workbook/Header and independent physical
metrology remain unreviewed. No new public page/body was acquired in this work.

Write y=V after charge and y=−V after discharge. The declared mathematical
class is

```text
g(u)=L+sum_k A_k exp(-u/tau_k), A_k>=0, 0<tau_k<=C.
```

The finite number of modes is arbitrary. Positive amplitudes and a constant
parameter model are extra premises;passivity alone does not establish them.
The source origin is reset only to the exact first printed time in each
existing window. C=1,4,16,64h and B=0,0.1,1mV are authored sensitivities.

## Necessary all-point bounds

For any u>0 let r=exp(−u/C). Every admitted mode obeys exp(−u/tau_k)<=r,so

```text
g(u)-r*g(0) = (1-r)*L + sum A_k*(exp(-u/tau_k)-r) <= (1-r)*L.
```

If all |g(u_i)−y_i|<=B,then

```text
L >= (y_i-B-r_i*(y_0+B))/(1-r_i),  i>0;
L <= min_i(y_i+B).
```

The lower bound takes the maximum across every noninitial retained point.
The upper bound includes every point. Empty intersection excludes this capped
positive class under B. A nonempty intersection alone does not construct a
curve,nor is the interval claimed sharp. Old decreasing/convex shape refutations
remain separate applicable exclusions. Finite dictionary rejection alone does
not exclude every continuous time constant in the capped class.

Use the parent's44bit coefficient z_i and its independently checked absolute
allowance eps=2^−42. Intersect [z_i/2^44−eps,z_i/2^44+eps] with[0,1]. For
positive time its upper endpoint is strictly below1. Minimize the fractional
lower expression across both coefficient endpoints. Its derivative sign is
the sign of y_i−y_0−2B,so no interior minimum is missed. The auditor instead
selects the minimizing endpoint by that sign. Both then maximize all points,
retaining the earliest active source indices. True exponentials are independently
enclosed with alternating Taylor sums at u/2^k<=1/16,28even/29odd terms and
88bit outward squaring. No float sign or grid-only exponential is accepted.

An admitted old finite-catalogue witness is also a witness for this broader
capped class if every nonzero mode has tau<=C and its certified uniform upper
error is<=B. Check its L lies in the necessary interval. Otherwise a nonempty
interval retains an unresolved realization question. Old primal/dual proofs
are pinned accepted evidence,not newly solved or independently re-proved here.

For the two-endpoint lower formula,independent endpoint ±B perturbations have
algebraic amplification (1+r)/(1−r). This grows as C greatly exceeds the window
horizon. The reported factor is not a statistical confidence interval,physical
instrument accuracy,a sharp full-data interval width or an experimental design
criterion with identified noise.

## Actual source witnesses when the time cap is removed

The old generic slow-mode theorem is reused rather than relabelled as novel.
An accepted source witness with certified error U<B supplies strict slack
s=B−U. For ANY A>0 define delta=s/2 and tau=max(128h,A*T/delta),where T>0
is the exact source-window horizon. With the old maximum mode64h,the new
mode is outside the parent catalogue and cap. Set

```text
g_A(u)=g(u)-A+A*exp(-u/tau).
```

It has an extra positive amplitude,unchanged start and oriented asymptote
L−A. For every0<=u<=T,the elementary bound0<=1−exp(−u/tau)<=u/tau gives
|g_A−g|<=A*T/tau<=delta. Therefore |g_A−y|<=U+delta<B at all source points
and the perturbation is bounded on the whole continuous window. The old
witness's own fit certificate remains a finite-source-point statement.

Arbitrary A proves the oriented intercept is unbounded below in the uncapped
mathematical class for that role. After discharge the corresponding physical-
sign intercept moves upward. The three listed0.01/0.1/1Vexamples are finite
illustrations;the universal formula supplies the unbounded-family argument.
This is finite-tolerance instability,not an exact-data alias. Actual physical
voltage/amplitude/time restrictions could remove these mathematical examples.

If U=B,the construction has no strictly positive certified slack. Retain
NO_CONSTRUCTION_AT_REGISTERED_BUDGET rather than changing B or claiming that
the intercept is identified. If the parent catalogue is not admitted,do not
invent a feasible starting witness or infer an uncapped exclusion solely from
that dictionary. All324 old roles and every648 capped card remain explicit.

No mathematical L is called measured equilibrium,OCV,hysteresis,physical R/C,
specific energy or a pack parameter. Source conditioning,temperature/current,
clock/voltage metrology,independent physical specimens and prospective transfer
must be supported before those engineering interpretations.
