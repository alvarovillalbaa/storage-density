# Normalization, all-rate repair and exact boundary exclusion

Last updated: 2026-11-20

The old [positive-spectrum](../positive-spectrum-v1/README.md),
[continuum-dual](../continuum-dual-v1/README.md) and
[workbook reconciliation](../lfp-workbook-v1/README.md) provide pinned inputs,
accepted bounds and metrology limits. No new external source is acquired.
The written derivations below concern the declared mathematical class only.

For a in [0,1] and x>0, let r(a,x)=(exp(-a*x)-exp(-x))/(1-exp(-x)). Then
r(0,x)=1 and r(1,x)=0. A normalized mass c>=0 corresponds to positive original
amplitude A=c/(1-exp(-x)), with a compensating free intercept. Thus a finite
positive collection of normalized modes is an allowed finite positive spectrum.
Very slow modes can imply enormous original amplitudes/intercepts; no physical
interpretation or bounded-element model is attached to these coefficients.

The closure modes r(a,0)=1-a and r(a,infinity)=1 at a=0, otherwise zero,
serve floating discovery only. Convert them to x=2^-32 and x=64/min(a>0),
respectively, before certifying any primal. Retained full-point dyadic intervals
enclose the actual finite-rate predictions, and their source error maximum is
a valid upper bound. Exact feasibility below 1 mV does not identify a mechanism
or supply a protected prediction test.

For any signed q with sum q=0 and L1norm<=1, its original exponential moment
is (1-exp(-x))*sum_i q_i*r(a_i,x). The monotone ratio's signed endpoint bounds
cover every finite/infinite rate cell. If B bounds the nonnegative supremum,
qcert=(q+B*(-1 at first,+1 at last))/(1+2B) has all moments<=0 and L1norm<=1.
Therefore dot(qcert,y) is a lower bound for every finite positive spectrum and
finite positive measure, independently of how q was proposed. Floating LP
success, subset constraints and finite rate-grid failure are not certificates.

There is a separate boundary distinction. Every nonzero positive measure on
strictly positive finite rates produces a strictly decreasing function at
distinct source times: exp(-a*x)>exp(-b*x) for a<b at every x>0. If a source
pair rises by exactly 2*epsilon, a nonincreasing epsilon fit must tie at that
pair. Strictly positive spectrum cannot do so. The zero measure is constant;
it cannot fit a complete source range exceeding 2*epsilon. Consequently such
a case is excluded at epsilon without asserting that the infimum is strictly
larger than epsilon. This rule is registered for the positive 1 mV budget only.

The primary uses pinned alternating exponential bounds; the audit uses positive
series, reciprocal bounds and directed squaring. It verifies every carried
prediction and continuum cell without importing discovery/tableau/primary
arithmetic. The written model, Fraction library, sources and accepted eight
closed parent proofs are shared. Certificate replay reuses proposal history;
it does not establish floating-search reproducibility or global optimization.
