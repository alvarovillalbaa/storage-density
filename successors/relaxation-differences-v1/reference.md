# Higher-order positive-mode restrictions at printed times

This successor retains the [parent shape theorem](../passive-relaxation-v1/reference.md)
and all its outcomes. It asks whether selected stronger necessary conditions
exclude any additional authored error budgets on the same exposed source points.
It does not fit a circuit or establish equilibrium.

For oriented voltage write `y(t)=L+integral exp(-lambda*t) dmu(lambda)` with
nonnegative measure on positive rates and finite values at the selected times.
Finite sums with positive amplitudes are included. Charge uses `y=V`, discharge
`y=-V`. Constant parameters, zero external current and same-sign initial modal
amplitudes are premises; electrical passivity alone does not establish them.

For distinct increasing nodes `t0,...,tk`, define

```
b_j = (-1)^k / product_{m!=j}(t_j-t_m)
a_j = b_j / sum_m abs(b_m)
ell(y) = sum_j a_j y_j.
```

The explicit divided-difference formula and derivative mean-value relation are
given in [NIST DLMF 3.3.35–36](https://dlmf.nist.gov/3.3#iii).
For each positive exponential, `(-1)^k d^k exp(-lambda*t)/dt^k` is nonnegative.
Thus its signed divided difference is nonnegative; the constant cancels for
`k>=1`. Integrating this finite linear combination against the nonnegative
measure preserves the sign. This argument only needs integrability of the
selected values; it does not differentiate an unbounded spectrum under an
integral. Consequently `ell(y)>=0` in the stated class. This is an application
of the standard formula, not a new characterization of all passive networks.

Since `sum abs(a)=1`, a uniform perturbation `|e_j|<=eta` changes ell by at most
eta. Every compatible curve therefore needs

```
eta >= max(0, -ell(y)).
```

For this one halfspace the bound is sharp: when ell is negative, choose
`e_j=eta*sign(a_j)` to reach equality. This perturbed vector need not obey any
other stencil or admit a positive exponential representation. Taking the maximum
over selected stencils and the accepted parent global shape optimum preserves
a necessary lower bound, but gives no joint optimum or sufficiency certificate.
Passing every selected inequality also does not test all node subsets/orders.

We register orders3/4, source-ordinal strides1/5/15, every complete starting
index, all18traces and all three parent windows. All324groups and232146stencils
are retained. A stride selects actual source times; it never substitutes a
nominal minute clock. Windows/stencils overlap and are dependent. The arbitrary
offset L cancels, so these tests do not estimate equilibrium. A change of time
origin or positive time unit leaves normalized weights and voltage-error bounds
unchanged.

The primary uses exact barycentric products. New audit arithmetic uses the
Newton recursion, including separate unit-vector recursions to obtain its
coefficient norm. Source parsers are the two immutable parent parsers. The
existing independent parent auditor rechecks its54primal/dual shape certificates;
that legacy verification is shared, not newly independent. The written
argument, source provenance and JSON serialization are shared. No formal
proof assistant or independent human assessor has verified this application.

## An explicit gap in decreasing/convex admission

On0<=t<=1h take `y(t)=4-2t+t^2/4+t^3/100` V. Its first derivative increases
from-2to-147/100V/h, and its second derivative increases from1/2to14/25V/h².
It is strictly decreasing and convex throughout. But its third derivative is
3/50V/h³>0. At nodes0,1/3,2/3,1h the normalized signed coefficients are
`[1,-3,3,-1]/8`. Their voltage margin is-1/3600V, excluding an exact positive-mode
interpolant and any such interpolant with uniform error below1/3600V at those
knots. Equality is attained in the one-halfspace problem only. No RC fit at
that error is asserted. This authored polynomial is neither a source trace nor
a physical experiment.

The0,0.1,1mV budgets remain authored sensitivities, not sensor uncertainty,
rounding coverage or model-error estimates. A conditional refusal does not
attribute its cause. Physical source clocks, conditioning, temperature, mixed
polarization, measurement error and supported spectrum constraints remain to
be independently reviewed before RC, equilibrium, chemistry or pack inference.

Source attribution and rights remain in the [original intake](../ocv-relaxation-v1/README.md).
No new source body, measurement, untouched holdout, installation or publication
is introduced. Freeze precedes the first complete matrix; first outcomes and
any failures remain immutable.
