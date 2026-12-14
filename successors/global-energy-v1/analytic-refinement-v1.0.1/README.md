# Positive-moment analytic refinement v1.0.1

Last updated: 2026-11-19

This additive version follows the valid but sometimes broad v1 block bounds.
All v1 code,first outcomes and numerical limits remain immutable. The
[protocol](protocol.json) explicitly records that prior outcomes were exposed
before this refinement was registered. It introduces no empirical confirmation.

Write u=c-1/2 and s=integral(u^2),so0<=s<=1/4. The exact positive entropy
expansion gives `W=-(w-2)u^2+sum a_n*u^(2n)`,with
`a_n=4^n/[2n(2n-1)]`. The same mean-zero Poincare inequality gives a gradient
contribution at least `(b_lower/2)*s`. Jensen gives
`integral(u^(2n))>=s^n`. Dropping positive entropy terms therefore yields

```
E[c]>=P_M(s)=(b_lower/2+2-w)*s+sum_(n=2..M) a_n*s^n.
```

The continuous endpoint convention follows by monotone convergence. These
inequalities need not be simultaneously attained by a physical or stationary
field. The polynomial is strictly convex. Endpoint derivative tests or an
80-step rational derivative-root bracket locate its minimum. A tangent at the
left bracket endpoint bounds that minimum below;endpoint values bound the
polynomial minimum above. That upper bound is not an upper bound for a
realizable profile's energy. Direct derivative/support checks use no primary
root-finder import.

Degrees2,8,32 supply three lower certificates per parent profile. Combine them
with the unchanged block bound by taking their maximum. Admissible upper
energy still comes only from the parent profile or uniform field. The resulting
finite excess-energy bounds do not declare an exact global minimizer,material
phase diagram,physical battery or aircraft response. See [first report](results/study.json),
[audit](results/audit.json) and [combined findings](../../../docs/results/2026/11-19/global-energy-findings.md).
