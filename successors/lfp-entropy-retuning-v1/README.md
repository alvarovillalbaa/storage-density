# Retuning the 300 °C LiₓFePO₄ coexistence contacts

Test the entire quartic excess-entropy family on the same frozen
quintic free-energy branch at 260 °C. Keep positive warming curvature
throughout the composition range and the graphical constraints from
the [previous study](../lfp-quartic-entropy-v1/README.md). The earlier
exclusion covers the reference quartic branch and Li-poor closure
compositions above 0.34 on the quintic branch. Repeat the previous
necessary curvature test over 0.33–0.34 to bridge the upper interval.

For a Li-poor closure `(x,T)`, write the excess curvature as
`H(s)=v+m(s−x)+c(s−x)²`. The zero curvature and stationarity conditions
fix `v` and `m`. Positive warming at 0.53 or a nonnegative curvature
at 286 °C at the Li-rich witness 0.762 gives a lower bound on `c`.
Use the same witness at both Li-poor temperature endpoints within
each cell. Its lower-bound model is affine in `1/(T−T₀)`, so the
endpoint checks extend to all temperatures between them.

At 300 °C define the tangent remainder at the lower contact `a`
relative to the tangent at the upper contact `b` as
`M(a,b)=g(a)−g(b)+(b−a)g'(b)`, with `g` divided by `RT₀`.
A common tangent requires zero remainder. Increasing `c` increases
`M` by the integral of a nonnegative weight times `(s−x)²`. The
proof encloses `M(a,0.455)` from below over the full lower-contact
band using the lower-bound model. It also checks positive curvature
at every `b` from 0.455 to 0.50. Since
`dM/db=(b−a)g''(b)`, the positive margin extends to the full contact
pair rectangle. Composition cells are covered by exact rational
mean-value bounds and certified logarithms.

The audit evaluates the full polynomial and its derivatives at the
same coverage boundaries using independently bounded Decimal logs
and a finer split in the Li-poor critical composition. The graphical
constraints are inherited from one proposed phase diagram.
[Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)
