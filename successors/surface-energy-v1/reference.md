# A sharp small-gradient interface cost

The functional and binodals are inherited from
[zero-gradient-v1](../zero-gradient-v1/reference.md). The theoretical context
is [Burch and Bazant (2009), equations 1 and 5](https://arxiv.org/html/0906.3869v1),
reopened on 2026-11-21. Their tensor gradient functional and regular-solution
mixing energy motivate this model family. Their surface reactions and material
examples supply no coefficient or measurement to this calculation. We use the
same authored dimensionless closed energy as earlier stages.

Let epsilon=sqrt(b)/pi. For fixed w>2, a<h=1-a are the two global bulk
minima, d=h-a, W(c)=f(c)-f(a)>=0 and B=W(1/2)>0. On the unit interval,

    E_b[c]-f(a) = integral[W(c)+epsilon²*c_s²/2]ds.

Admissible fields are H1, bounded in[0,1], with fixed interior mean a<m<h.
Boundary compositions are free. Natural endpoint derivatives vanish for smooth
minimizers; no periodic or Dirichlet constraint is imposed. One transition can
therefore connect two plateaus. Positive-b minima exist: the derivative term
controls the H1 seminorm, bounded compositions control the L2 norm, weak H1
compactness gives strong uniform convergence along a subsequence in one
dimension, and the continuous bulk term plus weak lower semicontinuity gives
attainment. This existence argument does not compute an optimizer.

## The interface integral can be enclosed efficiently

Put g(c)=sqrt(2W(c)) on[a,1/2]. It increases from0 to sqrt(2B).
For c>a, the sign of g'' is the sign of G=2W W''-(W')². Because
G'=2W f'''<0 on(a,1/2) and G(a)=0, g is concave. Its continuous endpoint
extension remains concave. Symmetry gives

    J(w)=integral_a^h g(c)dc=d*integral_0^1 g(a+d*t/2)dt.

On each t-cell a trapezoid underestimates a concave function and its midpoint
rectangle overestimates its integral. Summing outward node enclosures gives
two-sided bounds without a sampled-value upper assumption. Every endpoint and
midpoint is carried, including the exact zero at the binodal. The same tape
encloses J_N=integral_(a+d/N)^(h-d/N) g(c)dc for each registered N.

## A universal finite-stiffness lower bound

First, W(c)>=kappa*dist(c,{a,h})² globally, where kappa=4B/d². For a<c<1/2,
differentiate R=W/(c-a)². Its numerator is H=(c-a)f'-2W,
H'=(c-a)f''-f' and H''=(c-a)f'''<0; both H and H' start at0.
Thus R decreases to R(1/2)=4B/d². Below a, f''>=f''(a)>0 bounds the
quadratic ratio below by its limit at a, which is no smaller. Reflect for the
other half. Endpoint logarithms use continuous limits.

Let delta=d/N and A=kappa*d/N². If c>=a+delta everywhere, then

    W(c)>=A*(h-c)-A²/(4kappa).

For c<=1/2 the right side is at most A*d=kappa*delta²<=W(c).
For c>=1/2 this is the elementary square inequality
kappa*(h-c)²>=A*(h-c)-A²/(4kappa), including c>h. Integrating and reflecting
gives the lower bound for avoiding either well neighborhood:

    Lavoid=4B*(beta/N²-1/(4N⁴)),
    beta=min((h-m)/d,(m-a)/d).

Otherwise a continuous H1 field crosses from at most a+delta to at least
h-delta. The pointwise AM-GM inequality and the chain rule for the primitive
of g give

    integral[W+epsilon²*c_s²/2]>=epsilon*integral g(c)*|c_s|
                                  >=epsilon*J_N.

Hence every admissible field has excess at least max(0,min(Lavoid,epsilon*J_N)).
This is an all-field bound. No finite profile catalogue or Euler-Lagrange
shooting search substitutes for it. The implementation uses accepted lower
beta and B bounds and includes zero if the avoidance bound cannot certify
positivity. Failure of this sufficient lower is not a phase classification.

## An inventory-preserving upper and the exact leading coefficient

For eta>0 define a monotone transition implicitly by

    dc/ds=sqrt(2(W(c)+eta))/epsilon, from a to h.

Its length ell=epsilon*integral_a^h[2(W+eta)]^(-1/2)dc is finite and at most
epsilon*d/sqrt(2eta). Symmetry makes its mean composition exactly1/2. Attach
plateaus of lengths alpha-ell/2 and1-alpha-ell/2, where alpha=(h-m)/d.
When ell<2min(alpha,1-alpha), the field is admissible and preserves the mean.
It is continuous H1; jumps of its derivative at plateau joins are allowed.
Flat outer plateaus satisfy the endpoint no-gradient condition. No stationary
or dynamic solution is claimed for this trial.

By changing the integration variable from s to c, its excess is
epsilon*integral(2W+eta)/sqrt(2(W+eta))dc, bounded above by

    epsilon*(J+d*sqrt(2eta)).

Choose eta=epsilon. Then ell<=d*sqrt(epsilon/2) tends to0, while this upper
divided by epsilon tends to J. For any fixed sufficiently large N, Lavoid>0;
the universal lower divided by epsilon therefore tends to at least J_N as
epsilon decreases to0. Let N increase to infinity to obtain the sharp result

    lim_(b down to0) (min E_b-f(a))/sqrt(b)=J(w)/pi.

The mean is fixed inside the coexistence interval in this statement. It is
not uniform as the mean approaches a binodal; the plateau cap then vanishes.
Outside or at coexistence endpoints the accepted hull/Jensen proof already
gives the unique uniform global minimum for every b>=0, so its excess is0.
No interface coefficient is assigned to those uniform states.

For each of60interior means and N=8,32,128, set epsilon=(cap_lower/N²)².
The transition width is less than cap_lower/N² and both plateaus are positive.
Report b=pi²*epsilon² symbolically and with an outward interval; do not replace
it by the midpoint of that interval. The two-sided all-field infimum brackets
are finite-b results, not only an asymptotic formula. Compare their upper with
the earlier quintic recovery ceiling at this same b. A tighter ceiling is an
improvement in energy bounds, not a measured interface or optimizer comparison.

## Numerical and applicability boundaries

The primary reuses64digit directed Decimal free-energy arithmetic and a pinned
Machin pi enclosure. A separate auditor uses192bit integer-rounded96term
atanh logarithms, integer square roots, alternating64term Machin arithmetic,
root signs and a Taylor bound for the bulk minimum. It independently contains
every integrand node, reconstructs all quadrature sums, and verifies the finite
certificates by exact rational inequalities. These methods share accepted
source intervals, IO and the written derivation. This is not a formal proof
checker or independent physical validation.

All147views and1470old state labels remain. No full positive-b phase map,
stationary optimizer, calibrated interface width/energy, material gradient
coefficient, kinetics, nucleation barrier, hysteresis, voltage, Wh/kg or pack
improvement is inferred. The one-interface coefficient does not apply unchanged
to periodic or fixed-endpoint problems. No new empirical data, hardware,
consumer admission, publication or recovered-laptop merge.
