# Sixth-order local energy on the zero-quartic locus

Keep the [parent functional and fourth-order reduction](../marginal-quartic-v1/reference.md)
and its exact algebraic definition of the zero-quartic roots. This successor
addresses the parent's explicitly unresolved local case. All frozen parent
outcomes remain unchanged. No new empirical input or novelty-priority claim is
made. The [protocol](protocol.json) defines the numerical matrix and its limits.

## Full third-order complement

At b0=-f''(m)>0, let phi=cos(pi*s), psi=cos(2*pi*s), chi=cos(3*pi*s).
The fixed-mean, phi-orthogonal complement has quadratic energy
H[r]=b0/2*integral(r_s^2/pi^2-r^2), bounded below by
3*b0/(8*pi^2)*integral r_s^2. This controls its full H1 norm.
The parent gives d=-f3/(12*b0) and Q4=f4/64-f3^2/(192*b0).
Set Q4=0 and use r0=d*a^2*psi+e*a^3*chi.

Only psi is forced at order a^2. At order a^3, the forcing is
f3*d*phi*psi+f4*phi^3/6. Its first-mode projection is proportional to Q4
and vanishes here. The remaining forcing is entirely chi; every mode n>=4
is orthogonal. Thus minimizing the full third-order complement gives

    G=f3*d/4+f4/48,
    e=-G/(4*b0),
    Q6=2*b0*e^2+G*e+f4*d^2/16+f5*d/96+f6/2304.

The factors follow from exact integrals: phi*psi*chi=1/4,
phi^3*chi=1/8, phi^2*psi^2=1/4, phi^4*psi=1/4 and phi^6=5/16,
where each equality denotes the integral on the unit interval. Cubic psi^3
has zero integral. The third-mode Hessian is 8*b0, giving quadratic energy
2*b0*e^2. Fourth-order corrections to r do not change Q6: their cross terms
with d cancel by the order-two complement stationarity; all other modes are
orthogonal at this order. Source-free controls check this cancellation with
arbitrary fourth-order mode2 and mode4 corrections.

For an arbitrary perturbation write c=m+a*phi+r0+eta, with eta in the full
mean-zero, phi-orthogonal complement. Complement forcing through order a^3
has been cancelled. Taylor expansion and coercivity therefore give

    DeltaE=Q6*a^6+H[eta]+o(a^6+norm(eta,H1)^2).

For completeness, the residual term linear in eta is O(a^4)*norm(eta,H1).
Its ratio to a^6+norm(eta,H1)^2 is O(abs(a)), by Young's inequality.
Quadratic and higher eta remainders have a coefficient tending to zero.
Along r0, the Taylor remainder after order six is O(abs(a)^7), also little-o
of a^6. These estimates hold in a sufficiently small H1 neighborhood: in 1D
the embedding bounds the sup norm, keeping c away from zero and one, where
the required free-energy derivatives are bounded. All constants may depend
on the fixed interior root; no uniform neighborhood at a singular endpoint
is claimed. Positive Q6 and the positive complement bound then establish a
strict local uniform minimum for every sufficiently small nonzero perturbation.
This controls all modes, rather than just the displayed three-mode curve.

## Exact positive coefficient on the whole locus

Write q=m*(1-m), r=2*m-1, so r^2=1-4*q. On Q4=0,

    b0=(1-4*q)/(6*q*(1-3*q)),
    d=-(1-3*q)/(2*q*r),
    e=(1-3*q)^2/(8*q^2*(1-4*q)),
    Q6=(1-9*q+29*q^2-31*q^3)/(192*q^5*(1-4*q)).

One direct elimination gives
Q6=5*f4^3/(1536*f3^2)-f4*f5/(384*f3)+f6/2304. Substituting
f3=r/q^2, f4=2*(1-3*q)/q^3, f5=6*r*(1-2*q)/q^4 and
f6=24*(1-5*q+5*q^2)/q^5 yields the displayed rational expression.
The checker expands its numerator independently from these unreduced terms.

On t=4*q in (0,1), the numerator's cubic Bernstein coefficients are
1, 1/4, 5/48, 5/64. All basis functions are nonnegative and sum to one,
so the numerator is at least 5/64. The denominator is strictly positive on
0<q<1/4. Hence Q6>0 on the entire positive-stiffness zero-quartic locus,
not merely on the eight inherited example roots. Each w>2 has two reflected
roots on that locus. The w=2, m=1/2, b0=0 endpoint is outside the theorem.
No tricritical branch topology or parameter unfolding is inferred.

## Algebraic roots and finite energy checks

The inherited q and mean intervals enclose exact roots of the parent's
quadratic. Their endpoints are never substituted as an exact Q4=0 state.
Primary interval calculations use those root boxes and outward dyadic
coefficient/derivative rounding at 128 bits. Independent polynomial bisection
and square-root bisection refine the exact roots for a separate 192-bit
coefficient calculation. Root/source identities and all old state hashes are
rejoined before accepting any numerical enclosure.

At each inherited root, all three registered amplitudes produce smooth fields
with coefficients enclosing the exact d and e. They conserve mean and satisfy
both no-flux boundaries. A sum of amplitude absolute bounds gives a sufficient
composition-domain check. Laurent constant terms integrate the primary Taylor
polynomial through order eight with a ninth-derivative remainder. A separate
Chebyshev polynomial calculation integrates through order ten with an eleventh
remainder. Its interval must lie inside the primary interval. Every fixed
curve sign is retained; those finite checks do not replace the all-field proof.

The new conclusion is local only. Global minima and critical stiffness bounds,
physical material calibration, dynamics, barriers, hysteresis, OCV and pack
performance remain outside the claim. No source observation or old outcome is
rewritten, and these computational widths are not physical uncertainty.
