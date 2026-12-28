# Exact transfer from free endpoints to a periodic interval

Use the [original gradient functional](../finite-gradient-v1/reference.md)
at fixed mean `m` on a unit interval. Write `E_b[u]` for the
integral of `f(u) + b|u'|²/(2π²)`. The periodic class has
equal endpoint traces. The free class leaves those traces
unconstrained. The regular-solution potential is continuous at the
pure endpoints when extended by continuity.

## Equality of minimum energies

For any periodic field, define
`A(a) = integral_a^(a+1/2) (u(s)-m) ds` on the periodic
extension. This is continuous, and `A(a+1/2)=-A(a)`. It
has a zero, so both arcs at a balanced cut have mean `m`.
Rescale each half to the unit interval. The potential integral
of each rescaled field doubles, and its derivative integral
is half the value on its original half. If the two fields are
`v` and `w`, then
`E_b[u] = (E_(4b)[v] + E_(4b)[w])/2`.
Each term is bounded below by the free-endpoint infimum at
`4b`. This comparison holds for every periodic field.

For the reverse inequality, take any admissible free field
`v`. Put `v(2s)` on the first half and `v(2-2s)` on
the second. The traces agree both at the join and at the seam.
The lift preserves mean and the distribution of composition,
and its derivative integral is four times the original.
Its energy is exactly `E_(4b)[v]`. Therefore

\[
\inf_{\text{periodic},m} E_b
= \inf_{\text{free},m} E_{4b}
\]

for every positive `b`. A free minimizer lifts to an attaining
periodic field. If uniform is the unique free minimizer at
`4b`, any attaining periodic field must have two uniform
halves at a balanced cut and is therefore uniform. At a proven
coexistence threshold the constant and lifted nonconstant
minimizers tie, and the lift can also be translated around the
periodic domain.

## Consequences used in the replay

Each critical stiffness and both endpoints of each certified
threshold interval divide by four. A comparison strictly below
a threshold bracket admits a lower-energy field. Strictly above
it, uniform is unique. For exact thresholds the inherited
classification also resolves equality. A comparison inside an
interval remains unresolved unless a growing linear mode proves
that uniform is not a minimum.

The periodic mean-zero modes are sine and cosine at frequency
`2πn`. Their Hessian factors are `f''(m)+4bn²`, so their
first-mode sign is the same as the free-endpoint sign at stiffness
`4b`. If one keeps the same gradient length scale in the
inherited relation `b=(πλ/L)²`, a positive critical
domain length doubles. This is a geometric sensitivity of
the stated functional.

The exact audit re-joins the verified threshold records, checks
the 1,470 grid roles and directly integrates the 20 lifted
rational lower witnesses. Their composition distributions and
gradient integrals check the constructive side of the proof.
The balanced-cut argument gives the all-field lower bound.
[Refined threshold source](../coexistence-brackets-v1/README.md)
