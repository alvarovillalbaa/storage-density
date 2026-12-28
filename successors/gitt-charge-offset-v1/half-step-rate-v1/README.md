# Exact slope variation required within a half-step charge offset

Invert the [parent comparison](../README.md) at a span of
12.5 mAh. Keep one offset per file and the same 39 NMC811/graphite
windows, history families and current uncertainty.

Let `s` be the reciprocal of the allowed slope variation rate.
A positive voltage-slope band gap `g` requires charge separation
at least `g*s`. Each cross-file pair admits a forward or reverse
difference inequality. Both inequalities have nonnegative
coefficients of `s`. For a fixed collection of directions,
every positive circuit bounds the largest feasible `s`.
Same-file separations supply a finite initial upper bound.
The search explores direction branches in order of decreasing
possible `s` and keeps the first feasible witness.

The audit verifies witnesses and excludes larger `s` by an
exact finite perturbation. At the reported optimum, clear
the denominators of all possible arc weights. A simple
circuit has a nonzero slack at least the reciprocal of
that common denominator. Increase `s` by less than half
that slack divided by the maximum circuit coefficient.
No circuit with nonzero slack can change sign, and zero
slack circuits reproduce the infinitesimal test. For the
inclusive charge span, a second denominator bound permits
the parent's strict-width checker to test the closed case.

The trapezoidal inner and outer arms bound the exact required
smoothness under linearly interpolated current. The intersample
outer arm supplies a lower bound for all currents between
adjacent measurements. Only compatibility is inferred from
attaining histories. Absolute initial charge and any causal
rest-duration effect remain unmeasured.
