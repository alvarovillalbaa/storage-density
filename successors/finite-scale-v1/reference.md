# A certified finite spatial scale for every accepted interface

Last updated: 2026-11-22

This successor retains the exact model and endpoint brackets of finite-wall-v1.
It computes a spatial scale, not a physical length or time period. The complete
cohort contains all 48 positive-depth profiles, 12 separately retained infinite
limits and all 42 old stationary amplitude cards. Nineteen old cards have a
finite orbit and supply additional period controls; the 23 no-orbit cards stay
absent. The complete new calculation therefore has 67 finite period jobs.
All source outcomes are exposed. A selected source-backed period control is
exercised during development; this is an exploratory source extension, without
an untouched confirmation set or external preregistration.

## Remove the turning-point singularity

The unchanged energy is

    E[c] = integral_0^1 [f_w(c)+b*c_s^2/(2*pi^2)] ds,
    f_w(c)=c ln c+(1-c)ln(1-c)+w c(1-c).

The mean is 1/2, w>2 and b>0. Set epsilon=sqrt(b)/pi and u=c-1/2.
For a symmetric zero-mu orbit with turning amplitudes +/-delta, the first
integral is epsilon*c_s=sqrt(2(V(u)-V(delta))), where
V(u)=f_w(1/2+u)-f_w(1/2). The source brackets lie strictly below the binodal
amplitude. With u=delta*sin(theta), v=sin^2(theta), define

    D_delta(v)=[V(delta*sqrt(v))-V(delta)]/[delta^2*(1-v)],
    J=integral_0^1 F(x)dx,
    F(x)=D_delta(sin^2(pi*x/2))^(-1/2).

The lower-to-upper travel integral is T=pi*J/sqrt(2). The full reflected
oscillation has integral 2T; calling T the full oscillation would be a factor
of two error. Making the lower-to-upper transition span the unit domain gives

    epsilon=1/T=sqrt(2)/(pi*J), b=2/J^2.

The reflected spatial cycle then has source-coordinate length 2. None of
these quantities is a temporal period. An arbitrarily chosen physical
gradient length or material temperature is not introduced.

## A positive, stable denominator

Write r=4delta^2 and

    H(r)=atanh(sqrt(r))/sqrt(r)=sum_(j>=0) r^j/(2j+1),
    K_delta(z)=w-2H(r*z).

Changing the first-integral variable from u to u^2 shows that D_delta(v) is
the average of K_delta(z) over z in[v,1]. Hence

    K_delta(1)<=D_delta(v)<=K_delta(v),
    D_delta(1)=w-atanh(2delta)/delta.

The entropy series also shows that D decreases in both v and delta. Thus
literal endpoint evaluations enclose an entire accepted delta interval. We
intersect the free-energy difference quotient with the integral-mean bounds.
Within 2^-48 of v=1 we use only the mean bounds, avoiding division of a
rounded tiny difference by 1-v. At delta=0 the analytic limit D=w-2 is used
only as an authored unit control. It is not one of the selected finite orbits.

## A whole-cell curvature bound

All nonconstant coefficients in the entropy expansion of D are negative.
Consequently the largest magnitudes of D_v and D_vv occur at v=1 and the
largest admitted delta. At that delta, put

    A1=1/(1-r)-H(r),
    A2=r/(1-r)^2-3*A1/2,
    a=A1/2, bder=A2/3.

Differentiating the positive series gives |D_v|<=a and |D_vv|<=bder.
Both are strictly positive for delta>0. For clarity, their endpoint series are

    a=sum_(j>=1) j*r^j/(2j+1),
    bder=(2/3)*sum_(j>=2) j*(j-1)*r^j/(2j+1).

For a cell [l,r], D decreases with x, so a certified lower d at its right
endpoint is valid on the entire cell. Applying the chain rule to D^(-1/2),

    F_v<=a/(2*d^(3/2)),
    F_vv<=3*a^2/(4*d^(5/2))+bder/(2*d^(3/2)).

For v=sin^2(pi*x/2), |v_x|<=pi/2 and |v_xx|<=pi^2/2. Therefore

    |F_xx|<=M=pi^2*(F_vv/4+F_v/2).

This bound covers every x in the cell and every constant delta in its source
interval. It is not a sampled maximum or finite-difference derivative estimate.
The global a and bder can be large far from the turning point. To tighten
them without changing the error target, let v be the cell's upper v bound.
Differentiating the exact average identity gives

    a(v)=[K_delta(v)-D_delta(v)]/(1-v),
    bder(v)=[2a(v)+K_delta'(v)]/(1-v),
    K_delta'(v)=-[1/(1-rv)-H(rv)]/v,
    K_delta'(0)=-2r/3.

Positive entropy coefficients make both derivative magnitudes increase with
v and delta. Outward endpoint bounds in these identities therefore bound the
whole cell. We take the smaller of these valid local upper bounds and the
global ones. For 1-v<2^-24 the global bound avoids cancellation. The primary
adds a relative 2^-40 cushion to its curvature ceiling; this only enlarges
the remainder interval. The audit derives its own finer ceiling. These are
analytic whole-cell bounds, not a finite collection of derivative samples.

Taylor's theorem around the cell midpoint cancels the linear term after
integration and bounds the remainder by M*h^3/24. We enclose each cell by its
interval midpoint rectangle plus/minus that amount. A cell is accepted only
when its lower is positive and relative interval width is at most 1e-5.
Otherwise a deterministic dyadic subdivision continues within the frozen caps.
Accepted cells form a complete contiguous partition. Summing their bounds
retains the global relative target without a statistical error model.

The standard derivative-remainder context was checked in
[NIST DLMF section 3.5](https://dlmf.nist.gov/3.5) and the primary
[CLP numerical-integration text](https://clp.math.uky.edu/clp2/sec_numeric_int.html)
on 2026-11-22. The midpoint constant also follows directly from integrating
the second-order Taylor remainder above. The regularized denominator and
curvature formulas are explicit local derivations, without a novelty claim.

## Coordinates and global-status boundaries

For each old finite-width interval I_eta=width/epsilon, multiply by the new
epsilon interval. This encloses the quantile width as a fraction of the unit
domain. Symmetry gives the positions (1-width)/2 and (1+width)/2. Dependence
between the endpoint, width and period is handled by conservative interval
products; independence is not assumed. The target relative width is 1e-4.

The old reflection theorem can now be applied at these new b values. If the
enclosed lower b is at least (w-2)/2, the fundamental is a global mean-half
minimum, up to reflection. If the upper b is below this gate, retain only the
accepted antisymmetric-class minimum: this is not a proof of global failure.
A straddling b interval remains unresolved. The strict upper b<2w-4 follows
from the amplitude-period theorem, not from a rounded numerical endpoint.
The old 15 below-gate grid cases and off-half phase map are not relabeled.

At the 12 zero-depth source limits, J and T diverge while the fixed interior
quantile integral stays finite. Thus b, epsilon and the unit-domain quantile
width tend to zero; both quantile positions tend to 1/2. These are limits,
not finite positive-b Neumann profiles or attained phase-separated H1 fields
at zero gradient. The 23 old no-orbit cards receive no new finite period.

## Independent reconstruction and limits

The primary uses the existing directed 64-digit Decimal potential arithmetic,
32-term interval sine with a bounded alternating tail, a contained Machin pi
and integer roots. The separate auditor uses 192-bit rounded integer sine,
range-reduced 96-term logarithms, integer roots and exact rational cell bounds.
It rebuilds every retained cell without importing the primary kernel/study
or rerunning adaptive discovery. Covers, local tolerances, sums, scales and
coordinates are all checked. The 19 legacy J/b comparisons require overlap,
not nesting; narrower intervals are recorded separately. Source records,
Fraction, the written algebra and older integer primitives remain shared.
Independent denominator/derivative bounds and each cell integral are rounded
outward to 160 bits before further accumulation. The unchanged exact pi pair
is memoized and carried with outward 192-bit bounds. This bounds arithmetic
cost without replacing a remainder bound by a convergence heuristic.

[Burch and Bazant (2009), equations 1,2,5-7](https://arxiv.org/html/0906.3869v1)
were reopened for the regular-solution gradient and closed-boundary context.
No surface reactions or material-specific coefficient was imported. This work
does not establish a formal proof assistant result, independent human review,
physical length, kinetic stability, calibrated chemistry, voltage, Wh/kg,
battery benefit, native/consumer admission, hardware authority or publication.
All old sources, endpoint brackets, energy signs and first outcomes remain.
