# Upper coexistence bounds from composition transition energy

This calculation addresses the [one-dimensional regular-solution energy](../finite-gradient-v1/reference.md)
at fixed mean `m`. It covers the ten complementary pairs with interval-valued
transitions in the [composition-limit study](../peak-composition-v1/README.md).
The protocol retains the earlier finite-field lower certificates and exact
thresholds. Free-endpoint upper certificates transfer to periodic boundaries
at one quarter the stiffness by the [balanced-cut identity](../periodic-gradient-v1/README.md).

## Lower bound on energy along a composition transition

Write `M` for the continuous profile's maximum. A nonconstant field
has `M > m`. Partition the possible maxima above `m` using the frozen
composition lattice, with each bin represented by `[p,q]`. For a given
bin and slope `t`, choose `A >= 0` such that

```text
H(x) = f(x) - f(m) - t(x-m) + A >= 0  on [0,q].
```

The slope term integrates to zero at fixed mean on the unit interval.
With `k = b/(2π²)`, the excess above uniform therefore satisfies

```text
E_b[c] - f(m) = integral (H(c) + k*c'²) - A
             >= 2*sqrt(k) * integral_m^p sqrt(H(x)) dx - A.
```

The inequality follows by completing the square and integrating the
derivative of a primitive of `sqrt(H)` along a path from a point where
`c=m` to a point where `c=M`. Extra travel contributes nonnegative
cost. The continuous representative and absolute continuity of a
one-dimensional `H1` profile justify this argument. The same basic
gradient–potential inequality underlies Modica's interface analysis.
[Modica, 1987](https://archive.numdam.org/item/AIHPC_1987__4_5_487_0/)

For `S > 0` a lower enclosure of the displayed composition integral,
strictly positive excess follows at `b > π²*A²/(2*S²)`. For each lattice
cell `[u,v]`, the tangent at the midpoint plus quadratic curvature
remainder bounds `f` from below using `f'' >= 4 - 2w`. After subtracting
the affine terms, that concave quadratic has its minimum at an endpoint.
The bound holds at `0` and `1` by continuity. The routine rounds this
cell lower bound downward. It takes `A` from the least cell lower bound
up to `q` and sums lower rectangle enclosures for `sqrt(H)` from `m`
through `p`. The lattice is in composition, and the proof covers all
admissible spatial profiles.

## Combining certificates

For each bin also test the inherited entropy coefficient at
`min(q,1-m)` with either the Poincaré inequality or the inherited
lower bound on gradient-to-variance ratio evaluated at `p >= 3m/2`.
Those inequalities still hold if a field attains a bin endpoint.
Choose the smallest strict sufficient stiffness among the tested
certificates, rounded up to the next grid tick. Taking the maximum of
these strict sufficient ticks across all bins excludes every nonuniform
competitor at that stiffness. Report the smaller of this stiffness and
the inherited upper endpoint. The audit independently checks the
certificate chosen for every bin and reconstructs the complete grids.

An exploratory floating calculation preceded the method freeze. It
used sampled potential values and did not certify any upper bound.
The frozen execution uses directed rational enclosures throughout.
Its conclusions concern dimensionless static energy at fixed inventory.
Physical coefficients, transient kinetics and battery performance are
outside this calculation.
