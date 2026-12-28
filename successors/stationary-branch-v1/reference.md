# Symmetric stationary branches of the closed gradient functional

Last updated: 2026-11-19

This successor constructs stationary profiles at mean composition 1/2 in the
same authored functional as [finite-gradient-v1](../finite-gradient-v1/reference.md).
It changes no physical model coefficient and fits no measurement. The prior
seven interactions and four trial amplitudes are exposed inputs reused here;
two larger amplitudes extend the mathematical range. Amplitude, rather than
the parent's gradient grid, parameterizes the new profiles.

## First integral and orbit domain

Write u=c-1/2 and delta>0 for the endpoint amplitude. For symmetric profiles,
mu=0. The Euler equation b*c_ss/pi²=f'_w(c), multiplied by c_s, gives

    b*c_s²/(2*pi²) = f_w(c)-f_w(1/2+delta).

The endpoint derivatives vanish. Reflection u(1-s)=-u(s) gives mean 1/2.
Constant mu also gives the closed zero-flux boundary. These statements concern
the entire implicit smooth profile, not residuals at a few sampled knots.

Let A=w-2, a_n=4^n/[2n(2n-1)] and

    W(u)=f_w(1/2+u)-f_w(1/2)=-A*u²+sum_(n>=2) a_n*u^(2n),
    D_delta(v)=A-sum_(n>=2) a_n*delta^(2n-2)*(1+v+...+v^(n-1)).

With u=delta*sin(t), f(c)-f(c_endpoint)=delta²*cos²(t)*D_delta(sin²(t)).
All series coefficients are positive. D decreases strictly in v and delta;
its minimum on v in[0,1] is

    D_delta(1)=w-atanh(2*delta)/delta.

There is a finite-period monotone symmetric zero-mu orbit of this amplitude
exactly when this expression is positive. A negative value refuses this
specific family; it does not classify all non-symmetric stationary solutions.
At equality the endpoint is a bulk well and the period diverges; this limit
does not produce a finite positive-b orbit. No selected card is at equality.

## Period, energy and profile coordinates

Put t=pi*x/2 and define integrals on x in[0,1]:

    J = integral 1/sqrt(D_delta(sin²(pi*x/2))) dx,
    K = integral cos²(pi*x/2)*sqrt(D_delta(sin²(pi*x/2))) dx.
    b_1 = 2/J², G = delta²*K/J,
    E[c_delta]-E[1/2] = W(delta)+2*G.

G is the positive gradient contribution. On the right half, c=1/2+delta*sin(t)
and s=1/2+(1/2)*J_partial(x)/J. Reflection supplies the left half. Five enclosed
right-half knots are reported as implicit quadrature coordinates; they are
not a finite-difference time evolution or a physical concentration measurement.

As delta increases, D decreases, J increases and b_1 decreases strictly.
At delta->0, b_1->2w-4. At the bulk-well amplitude, J diverges and b_1->0
(the endpoint zero of D is quadratic in pi/2-t). Thus for w>2 each b in
(0,2w-4) has exactly one amplitude in this monotone symmetric family.
This is not a complete finite-domain miscibility map.

Along that smooth branch, stationarity and the natural boundary remove
profile variations from the energy derivative:

    dE/d(delta) = [integral c_s² ds/(2*pi²)] * db_1/d(delta) < 0.

The uniform limit therefore proves E[c_delta]<E[1/2] for every eligible
amplitude. The direct numerical energy enclosure is reported independently:
if it crosses zero, its numerical sign remains INDETERMINATE. The theorem
does not turn that enclosure into a resolved numerical sign. Neither argument
proves that the fundamental profile minimizes over all admissible profiles.

## Replicated stationary profiles are not automatically equilibrium minima

Concatenating n reflected half-periods gives a stationary mean-half profile
at b_n=b_1/n². Its distribution of potential values and total energy equal
the fundamental's at b_1. At that same b_n the stretched single-transition
profile c_delta(s) is an admissible competitor with identical mean and
potential distribution but gradient contribution G/n². Hence

    E[stretched]-E[n-replica] = -(1-1/n²)*G < 0, for n>=2.

This explicitly excludes these replicated profiles from global minimality.
It does not prove their local or dynamical stability. For n=1 the competitor
is identical and global status stays NOT_DETERMINED. The stretched competitor
need not itself be stationary at b_n in order to disprove global minimality.

## Numerical enclosure and independent check

The primary uses Decimal60 directed operations, a rational Machin pi enclosure,
30-term interval sine Taylor arithmetic and 128 positive entropy terms.
For r=4*delta², the omitted denominator series is bounded uniformly by

    T_D = r^(M+1)/[2*delta²*(2M+1)*(1-r)], M=128.

This follows from S_n(v)<=n and the decreasing factor 1/(2n-1).
The potential tail is at most delta²*T_D. Positive-polynomial Horner evaluation
encloses D; every selected endpoint sign must be strict. Square roots are
correctly rounded Decimal results expanded to adjacent representable values.
J's integrand increases and K's decreases. Left/right Darboux sums on 2,048
equal angle intervals therefore enclose the exact integrals, with series,
trigonometric and arithmetic rounding propagated. Reported endpoints round
outward onto the dyadic grid 2^-60. The authored b-width gate is 1/128;
it is an arithmetic resolution gate, not a physical tolerance.

The independent checker imports neither primary numerical module nor study.
It uses Decimal100 log free energies, a different arctangent identity for pi,
45 sine terms and 4,096 Darboux intervals. Its 1e-50 point pad is a conservative
consistency allowance on these finite cards, not a separately certified
interval implementation. It verifies that its finer bounds nest inside the
primary enclosures. Functional equations, monotonicity arguments, Decimal
backend, source records and written proofs are shared assumptions. These are
numerical/theoretical model checks, not independent empirical confirmation
or a machine-checked formal proof.

## Source boundary

[Burch and Bazant (2009), equations1,2,5–7 and the CH discussion](https://arxiv.org/html/0906.3869v1)
were inspected on 2026-11-19 for the gradient functional, regular-solution
potential, natural boundary and closed no-flux setting. The paper also treats
surface reactions; those are excluded here. Its material-specific parameters,
particle lengths and experimental statements are not imported. The branch,
energy and competitor derivations above concern the authored normalized
model only. No physical temperature, mobility, time, electrode OCV, pack energy
or improved battery chemistry follows.
