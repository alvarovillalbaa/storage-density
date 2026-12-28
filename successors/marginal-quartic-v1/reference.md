# Nonlinear uniform-state behavior at marginality

Use the same [closed functional](../finite-gradient-v1/reference.md) and
[continuous gradient parameters](../gradient-thresholds-v1/reference.md).
The source model context remains [Burch and Bazant (2009)](https://arxiv.org/html/0906.3869v1),
which distinguishes the closed Cahn-Hilliard problem from surface reactions.
No physical parameter or experimental result is imported. The calculations
below are a local mathematical reduction, with no novelty-priority claim.

Write E[c]=integral[f(c)+b*c_s^2/(2*pi^2)]ds on the unit interval,
f(c)=c*ln(c)+(1-c)*ln(1-c)+w*c*(1-c), and fix mean m in (0,1).
Let b0=-f''(m)>0. At b=b0, the first mean-zero Neumann cosine is marginal;
mode n>=2 has Hessian factor b0*(n^2-1)>=3*b0. The mean direction is excluded.
Thus absence of linear growth at this boundary does not settle nonlinear
local minimality.

## The full second-order complement

Put phi=cos(pi*s), psi=cos(2*pi*s), and c=m+a*phi+r, where r has zero mean
and is L2-orthogonal to phi. The quadratic form on r is

    H[r]=b0/2*integral[r_s^2/pi^2-r^2]ds
        >=3*b0/(8*pi^2)*integral r_s^2 ds.

This controls the full H1 norm on that complement, by its Poincare inequality.
The only order-a^2 forcing is from phi^2=(1+psi)/2. Every higher cosine is
orthogonal to it, so minimizing the full second-order complement reduces
exactly to r=d*a^2*psi. This does not assume that arbitrary fields contain
only two modes.

The integrals of phi^4, phi^2*psi and psi^2 are 3/8, 1/4 and 1/2. Consequently

    E[m+a*phi+d*a^2*psi]-E[m]
      =a^4*(f4/64+f3*d/8+3*b0*d^2/4)+O(a^5),
    dstar=-f3/(12*b0),
    Q4=f4/64-f3^2/(192*b0).

For the full complement let r=dstar*a^2*psi+eta. Square completion gives

    DeltaE=Q4*a^4+H[eta]+o(a^4+norm(eta,H1)^2).

Here is the remainder justification. The H1 embedding on a bounded 1D interval
keeps sufficiently small perturbations in a compact subinterval of (0,1), so
all derivatives of f through order five are uniformly bounded. Cubic terms
after the a^2*r term have bounds O((abs(a)+norm(r,H1))*norm(r,H1)^2).
Quartic cross terms have bounds O(abs(a)^3*norm(r,H1)) and higher mixed powers.
The fifth Taylor remainder is O(norm(a*phi+r,H1)^5). After substituting
r=dstar*a^2*psi+eta, these are little-o of a^4+norm(eta,H1)^2: for example,
abs(a)^3*norm(eta) is bounded by a constant times
abs(a)*(a^4+norm(eta)^2). The positive complement bound absorbs them.

Therefore Q4>0 proves a strict local uniform minimum in the fixed-mean H1
topology. Q4<0 supplies a sequence of arbitrarily small, smooth, lower-energy
fields, and uniform is not a local minimum. Q4=0 gives neither conclusion.
There is no claim of dynamic attraction, a stationary branch, a barrier or
global minimality. Admissible two-mode trials obey both no-flux boundaries:
c_s and c_sss vanish at endpoints, hence mu_s also vanishes.

## A continuous sign-change locus

With q=m*(1-m), the entropy derivatives are
f3=(2m-1)/q^2 and f4=2*(1-3q)/q^3. On the positive b0 domain, the sign of Q4
is the opposite of P(q)=36*w*q^2-(12*w+22)*q+7. For w>2,
P(1/(2w))=(w-2)/w>0 and P(1/4)=3*(2-w)/4<0. The upward quadratic therefore
has one and only one root in that interval; the other exceeds 1/4.
The root is qstar=14/(12*w+22+sqrt((12*w+22)^2-1008*w)).
Map it to mstar=(1-sqrt(1-4*qstar))/2 and its reflection. The positive-b0
domain starts at mspin=(1-sqrt(1-2/w))/2. The open mean bands
(mspin,mstar) and (1-mstar,1-mspin) have Q4<0; the center open band has Q4>0.
These are sign regions at each mean's own b0, not one fixed-b miscibility map.
The zero-quartic endpoints remain unresolved without higher-order analysis.
They are not labelled tricritical points. For w<=2, b0 is never positive.

## Finite constructive checks

For negative Q4 the protocol halves an authored amplitude until the exact
fourth Taylor integral plus a rigorous fifth remainder is negative. The
coefficient integral uses Laurent constant terms. A separate checker uses
cos(2theta)=2*cos(theta)^2-1 and exact even cosine moments, evaluates through
order six and bounds the seventh remainder. No floating transcendental value
or numerical quadrature is needed. The independent interval must fit inside
the primary enclosure. A root checker verifies rational polynomial signs and
composition/root containment independently of the primary square-root code.

For a finite field K=integral c_s^2/(2*pi^2)>0 and energy upper U<0 at b0,
the same field has energy upper U/2 at btop=b0-U/(2K). Throughout the open
b interval (b0,btop), uniform is a strict local but non-global minimum.
This constructive band can be much smaller than a prior finite-amplitude
catalog band; no improvement of that catalog's global critical lower bound is
asserted. All 147 parent views and 1,470 original dispositions remain intact.
