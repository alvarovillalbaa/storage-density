# From stationary half-mean branches to global minima in a certified band

Keep the closed dimensionless functional of
[stationary-branch-v1](../stationary-branch-v1/reference.md):

    E_b[c]=int_0^1 [f_w(c)+b*c_s^2/(2*pi^2)] ds,
    f_w(c)=c ln c+(1-c)ln(1-c)+w c(1-c),
    c in H1,0<=c<=1,int c=1/2,b>0.

Endpoint compositions are free. No pointwise derivative boundary condition is
imposed on general H1competitors. Smooth stationary profiles have natural
Neumann endpoints and constant chemical potential. The parent fixes a unique
symmetric monotone zero-mu amplitude for every w>2,0<b<2w-4. It proves lower
energy than uniform, but leaves global minimality over all mean-half fields
undetermined. This new theorem answers that question in a stated positive-bband.
It imports no material parameters and changes no previous protocol or outcome.

## Reflection separates the first and second spatial modes

Put u=c-1/2,A=w-2 and define

    v(s)=[u(s)+u(1-s)]/2,
    z(s)=[u(s)-u(1-s)]/2.

Then v is reflection-even with mean0,z is reflection-odd and automatically has
mean0,and their derivatives are L2orthogonal. The projected composition1/2+z
remains in[0,1],since |z|<=1/2,so it is admissible. Reflection-even mean-zero
H1functions contain only cosine indices2,4,... in the Neumann form basis.
Consequently

    int v_s^2 >=4*pi^2*int v^2.

This is a form-domain spectral inequality, not an assertion that every
competitor satisfies classical Neumann endpoint derivatives.

The continuous entropy expansion on[-1/2,1/2] is

    f_w(1/2+u)-f_w(1/2)
      = -A*u^2+sum_(n>=2) a_n*u^(2n),
    a_n=4^n/[2n(2n-1)]>0, a_2=4/3.

At the endpoints the series converges absolutely (terms are O(1/n^2)), so
uniform convergence justifies integration and pairing. For each n,

    [(v+z)^(2n)+(v-z)^(2n)]/2-z^(2n)
      =sum_(j=1)^n binom(2n,2j)*v^(2j)*z^(2n-2j)>=0.

Keeping only the quartic contribution and using gradient orthogonality gives
the global, all-field inequality

    E_b[1/2+u]-E_b[1/2+z]
      >= (2*b-A)*int v^2+(4/3)*int v^4+8*int v^2*z^2.

For b>=A/2 this is strictly positive unless v=0. In particular every global
mean-half minimizer is antisymmetric. Equality at b=A/2 is included because
the fourth-power integral is positive for every nonzero v. This projection
argument is independent of a finite profile catalogue or quadrature grid.

## The entire antisymmetric class has a unique fundamental pair

First consider arbitrary b>0,w>2 in the antisymmetric class. A minimizer exists
by the direct method: bounded composition and the positive gradient coefficient
bound H1,one-dimensional compactness supplies uniform convergence,and the
continuous potential plus weak lower semicontinuity retain the minimum.
Antisymmetry is closed under these limits.

An antisymmetric field is determined by its restriction to[0,1/2],with value0
for u at the center. Its energy is twice that half-interval energy. There is
no remaining inventory constraint on the half. Replacing u there by |u|
preserves energy. Let delta_eq be the positive bulk-well amplitude,defined by
atanh(2delta_eq)/delta_eq=w. The parent potential analysis gives0<delta_eq<1/2,
strict decrease of V(u)=f_w(1/2+u)-f_w(1/2) on(0,delta_eq),and strict increase
above delta_eq. Clipping |u| at delta_eq cannot increase its derivative energy
and strictly lowers potential wherever the clip acts. Every class minimizer
therefore lies in[-delta_eq,delta_eq],strictly inside the composition obstacles.

The absolute-value minimizer now satisfies the ordinary unconstrained Euler
equation on the half interval,

    (b/pi^2)*u_ss=V'(u), u_s(0)=0, u(1/2)=0.

Here V is smooth on the clipped range. Regularity gives C2,including the
natural derivative at the free outer endpoint. If a nonnegative solution
vanished at an interior point,its derivative there would vanish;ODEuniqueness
would make it identically0. The same holds at the outer endpoint by its
Neumann condition. If it reached delta_eq,its derivative would vanish at that
maximum and uniqueness would make it constant delta_eq,contradicting the center
trace. Thus every nonzero absolute-value minimizer satisfies

    0<u<delta_eq on[0,1/2), u_ss<0, u_s<0 on(0,1/2].

The original minimizer cannot change sign on the half,since its absolute value
has no interior zero. It is therefore one of two reflected monotone profiles.
The accepted strict period/amplitude monotonicity identifies exactly one such
amplitude at each0<b<2w-4. This proves that the parent fundamental pair minimizes
over the entire antisymmetric class, rather than merely among stationary trials.

For completeness,the full uniform threshold is the accepted center result.
Mean-zero Poincare and the same entropy series give

    E_b[1/2+u]-E_b[1/2]
      >=(b/2-A)*int u^2+(4/3)*int u^4.

At b>=2A the uniform state is uniquely global,including equality. Below2A,
a sufficiently small epsilon*cos(pi*s) has leading energy
(b-2A)*epsilon^2/4<0,so the class minimizer is nonzero. There are exactly two
reflected class minima for0<b<2A. None of these facts identifies physical kinetics.

Combining the two proofs supplies the new full mean-half characterization

    (w-2)/2 <= b < 2w-4:
      exactly the reflected fundamental pair globally minimizes over all fields;
    b >= 2w-4:
      uniform composition uniquely minimizes.

For0<b<(w-2)/2,the fundamental is a class minimum,but its global status among
all mean-half fields is not settled by this argument. This open region is
retained explicitly. No off-half global characterization follows.

## The projection gate is sharp, without settling the lower band

The even trial u=e*cos(2*pi*s) projects to z=0. Its exact leading energy is

    E_b[1/2+u]-E_b[1/2]=(b-A/2)*e^2+O(e^4).

For every0<b<A/2,sufficiently small e gives negative energy. Projection to0
then increases energy. Thus the gate cannot be lowered for the universal
projection-reduces-energy statement. This counterexample does not show that
the fundamental fails global minimality below the gate;the two questions differ.

The36authored probes use four interactions,three gate multipliers and three
amplitudes,all fixed before the complete matrix. For these cosine profiles,

    E-f_w(1/2)=(b-w/2)*e^2+H(e),
    H(e)=sum_(n>=1) binom(2n,n)*e^(2n)/[2n(2n-1)].

After Mterms the positive omitted tail is bounded above by

    (4e^2)^(M+1)/[2(M+1)(2M+1)(1-4e^2)].

The primary uses48terms and outward96bit dyadic endpoints. A separate audit
uses192bit outward arithmetic and the closed form

    H(e)=ln((1+sqrt(1-4e^2))/2)+1-sqrt(1-4e^2).

To derive it,factor1+t*cos(theta)=a*(1+2r*cos(theta)+r^2),where
t=2e,a=(1+sqrt(1-t^2))/2,r=t/(1+sqrt(1-t^2)). The absolutely convergent log
Fourier series has constant ln a and first cosine coefficient2r. Averaging
(1+t*cos(theta))*ln(1+t*cos(theta)) gives ln a+t*r=ln a+1-sqrt(1-t^2).
No floating trigonometric sampler or fitted concentration profile is used.

## Source application and explicit proof boundaries

The full42amplitude cards/126replication slots are retained. For each accepted
fundamental,compare the lower bound of its old exact branch-stiffness enclosure
with(w-2)/2. A straddling interval stays unresolved;an upper below the gate
proves only class minimality. The exact source b is2/J(delta)^2,not its interval
midpoint. Its strict b<2w-4 follows from the accepted whole period theorem.
Replicated n>=2profiles keep their previous strict stretched-competitor
exclusions. No-orbit cards stay no-orbit and never become uniform profiles.

All147views/1470source states remain byte-for-byte data inputs. A separate70role
mean-half source-grid overlay states only the new optimizer class,implicitly
identified by the period equation. No new amplitude inversion,profile point,
optimizer energy or physical phase-map value is computed. Six old numerical
energy signs remain indeterminate,even where a new global theorem applies.
The accepted primary period enclosures and the older finer consistency audit
(which used numerical point pads) are reused,not promoted into two independent
rigorous period implementations or globally rerun proofs.

[Burch and Bazant2009](https://arxiv.org/html/0906.3869v1) was rechecked for
regular-solution/gradient context. The abstract and initial model in
[Dai,Li and Luong2020](https://mathweb.ucsd.edu/~bli/publications/DaiLiLuong_SIAP2020.pdf)
were inspected as variational context. Their Dirichlet quartic problem is not
this logarithmic free-endpoint constrained problem,so its minimizer conclusions
are not transferred here. The reflection and half-interval argument above is
explicit local reasoning,without a novelty-priority claim.

The source records,model,global variational proof,Fraction and source IO are
shared. The scalar probe implementations differ. There is no formal proof
assistant or independent human/physical review. No physical gradient,length,
temperature,interface energy,mobility,time,voltage,Wh/kg or battery/pack gain
is identified. No empirical body,measurement,native/consumer admission,hardware,
publication,operating authority or recovered-laptop reconciliation is supplied.
