# Zero gradient cost does not guarantee an attained continuous interface

Date: 2026-11-20. Scientific version `en02/zero-gradient/1.0.0`;
accepted audit correction `en02/zero-gradient-audit/1.0.1`.

The [complete study](../../../../successors/zero-gradient-v1/results/study.json)
classifies all 147 inherited interaction/mean views at exactly zero gradient
stiffness. **60 H1 infima are not attained; 87 views have unique uniform global
minima.** The same 60 bulk infima are attained by measurable two-valued mixtures.
The distinction comes from the function space, without a change in energy or
inventory. All 1,470 earlier positive-stiffness state labels remain unchanged.

The [reference](../../../../successors/zero-gradient-v1/reference.md) gives the
all-mean proof. For w>2, the equal global minima occur at a and 1−a. At an
interior coexistence mean, equality with the bulk hull requires a field taking
only those two values. A continuous H1 field on a connected interval cannot do
so at a nontrivial phase fraction. The discontinuous measurable mixture can.
Outside and at the binodal means, uniform uniquely minimizes. For w≤2, strict
convexity gives a unique uniform global minimum for every mean.

## Critical endpoint and local behavior

At zero stiffness, 102 sampled views are strict local uniform minima with
positive curvature, 44 are not local minima, and one is the critical strict
global uniform minimum. The eight off-center continuous spinodal boundaries
also have exact-sign cubic descent witnesses. No marginal case is silently
called stable from its Hessian alone.

The endpoint w=2, mean=1/2, excluded by the earlier positive-stiffness
sixth-order reduction, obeys

```text
E_0[c]−E_0[1/2] >= (4/3) integral(c−1/2)^4 ds.
```

Thus it is a unique global minimum despite a zero Hessian in every mode.
This result uses a direct positive entropy expansion; it does not divide by
zero or extend the earlier complement-coercivity estimate. Three registered
finite cosine amplitudes have separately checked positive energy enclosures.

## A constructive limit with inventory preserved

All 60 interior coexistence means retain three registered widths, giving 180
trial profiles. Each joins the two bulk compositions through a C2 quintic ramp
S(t)=10t³−15t⁴+6t⁵, with plateau lengths adjusted by half the ramp width.
The exact identities ∫S=1/2 and ∫(S')²=10/7 preserve inventory and bound energy.
There is no stationary-profile or time-evolution claim.

For d=1−2a and B=f(1/2)−f(a), each profile satisfies

```text
E_b[c_tau]−f(a) <= B*tau + 5*b*d^2/(7*pi^2*tau).
At b=tau^2: E_b[c_tau]−f(a) <= tau*(B+5*d^2/63).
```

The bulk hull is a lower bound for all b≥0. The recovery family proves that the
positive-stiffness minimum-energy infimum tends to that hull as b decreases to
zero, with a conservative O(√b) upper rate for each fixed interior mean.
These are bounds on trial excess energy, not computed optimal energies,
surface tensions or physical interface widths. The finite positive-b phase
map and optimizer remain open. The earlier 56 unresolved critical-stiffness
intervals are not relabelled as solved.

## Accepted verification and the preserved failure

The [first audit](../../../../successors/zero-gradient-v1/results/audit.json)
failed: Decimal80 division at w=4, mean=1/2 produced a final-place deviation
from the exact singleton lever fraction 1/2. The primary outcome and frozen
auditor are unchanged. The separately frozen
[correction](../../../../successors/zero-gradient-v1/audit-correction-v1.0.1/README.md)
inserts only the exact mean-half identity into hash-pinned original audit bytes.
It creates no source copy and relaxes no tolerance. The matrix was already
exposed; the corrected route is a replay, without fresh holdout evidence.

The [accepted audit](../../../../successors/zero-gradient-v1/audit-correction-v1.0.1/results/audit.json)
independently solves four binodals in Decimal80, checks all 147 infimum energies
and classifications, all 180 recovery bounds, eight boundary witnesses and
three critical series enclosures. It imports no primary model. The source
intervals and written theory are shared; this is not a formal proof checker.

The [verification](zero-gradient-verification.json) binds 13 scientific controls
and two correction controls per runtime, four exact study/corrected-audit replays
on existing Python 3.11/3.12 runtimes, 12 actual-report corruptions refused,
seven derived FND artifacts / 21 tamper refusals, and 338 CSV rows / 4,033 cells
read back. Native checks retain 25 units per runtime, all 824 pilot/main attempts,
816 independent Decimal balances and 31 FND records. The earlier failed audit
and all prior source/model failures remain bound alongside the accepted result.

No new measured specimen, material calibration, physical gradient coefficient,
temperature, length, kinetic time, OCV, Wh/kg, chemistry ranking or pack response
is supplied. Actual interfaces, elastic/surface/reaction physics, kinetics,
barriers, hysteresis and independent physical validation remain open. No source
acquisition, installation, hardware, publication or operating authority occurred.
Source export/fresh installation remain storage-gated; recovered laptop data
has not been inspected or merged. Explicit source and successor identities
support later comparison across the separated repositories.
