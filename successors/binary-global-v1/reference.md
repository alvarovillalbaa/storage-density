# All-composition, all-volume model bound

Only nonreacting O2/water is considered, with H2 absent. The original PR constants
and mixing rules are retained exactly as serialized in the parent parameter
card. The [NIST TDE PR reference](https://trc.nist.gov/TDE/Help/TDE103b/Model_Fitting_Control_Center/Activity_Coefficient_Model_Fitting/BinaryEOS-Peng-Robinson.htm)
supports that equation family and its conventional mixing rules. It does not
validate this implementation or the retained fluid parameters.

Let x be the O2 mole fraction, h = x ln x + (1-x) ln(1-x),
a = aO*x^2 + 2*(1-k)*sqrt(aO*aW)*x*(1-x) + aW*(1-x)^2,
b = bW+(bO-bW)*x, B = P*b/(R*T), and C = a/(2*sqrt(2)*b*R*T).
Set w = ln(v/b-1), so 0<=x<=1 and every physical v>b corresponds to real w.
The continuous objective after subtracting an exact affine chemical-potential
plane is

```
F(x,w) = h - ln(B) - w
         - C*ln((2+exp(w)+sqrt(2))/(2+exp(w)-sqrt(2)))
         + B*(1+exp(w)) - 1 - x*muO - (1-x)*muW.
```

This is the PR residual Helmholtz energy plus ideal mixing and density terms,
Legendre transformed by P*v. At stationary EOS volumes its value before plane
subtraction is sum_i x_i*(ln(x_i)+ln(phi_i)). Pure-species standard-state affine
terms cancel when comparing configurations at the same T, P and total species.
No stationary-volume assumption is required for the global lower bound.

The alternate expression sets z=b/v=1/(1+exp(w)). Its residual Helmholtz term is
`-ln(1-z)-C*ln((1+(1+sqrt(2))*z)/(1+(1-sqrt(2))*z))`;
the remaining terms are `h+B*(1+exp(w))-1-ln(B*(1+exp(w)))-plane`.
Both equivalent expressions must admit each accepted cell. They share interval
arithmetic and second-order automatic differentiation and are not independent
software implementations.

The plane is defined by the parent liquid ln(x_i)+ln(phi_i), rounded to exactly
40 decimal places with half-even rounding. This fixes a particular exact decimal
plane, not an interval estimate of physical chemical potentials. Parent liquid
and vapor compositions and volumes are retained decimal inputs. Their mapped w
and objective values are enclosed separately. They guide partition evaluation;
they are not new initial conditions or unseen confirmation cases.

For a compact cell the first lower bound is natural interval evaluation, with
the convex entropy range including exact 0*ln(0)=0 limits. Interior cells also
use a centered second-order Taylor lower bound. If interval Hessian bounds give
positive d0,d1 on the diagonal and absolute off-diagonal at most c, with
c^2<d0*d1, then rho=c/sqrt(d0*d1)<1 and
`H >= (1-rho)*diag(d0,d1)` as quadratic forms throughout the cell. Completing
the square gives `F >= F(center)-sum_i |gradient_i(center)|^2/(2*m_i)` with
`m_i=(1-rho)*di`. All arithmetic in these bounds is outward rounded. Cells
touching x=0 or 1 use natural bounds only; logarithmic entropy derivatives are
never evaluated there.

The compact domain is [0,1] times [-32,12]. Dyadic path symbols a/b split the
composition interval and c/d split w. The checker reconstructs exact rational
boxes and requires a complete binary partition with no overlaps or holes.
The split coordinate is the larger normalized side; the traversal is fixed.
For each leaf the checker recalculates both bounds and their selected methods.
No unvisited or unresolved region can be labelled certified.

For the tails let Bmin<=B<=Bmax and
`Cmax=max(aO,aW,(1-k)*sqrt(aO*aW))/(2*sqrt(2)*min(bO,bW)*R*T)`.
The quadratic mixing weights are nonnegative and sum to one. Since C>=0,
the attraction logarithm is bounded by its w->-infinity limit
`L0=ln((2+sqrt(2))/(2-sqrt(2)))`. With
`K=-ln(2)-ln(Bmax)-Cmax*L0+Bmin-1-max(muO,muW)`,
`F>=K-w+Bmin*exp(w)`. Thus w<=wl has lower bound K-wl.
For w>=wu, K-wu+Bmin*exp(wu) is a lower bound if
`Bmin*exp(wu)-1>=0`. All three tail gates must be nonnegative.
The tail derivation applies to the three positive-attraction cards only.

If every cell gives F>=-epsilon, all volume tails pass, and the maximum
candidate endpoint upper bound is U, then any convex combination of those two
candidate phases has global model optimality gap at most epsilon+U, at its
constructed bulk composition. This bounds possible gain from arbitrarily many
binary phases. It does not establish exact coexistence, an observed phase
fraction, parameter uncertainty, apparatus behavior or experimental accuracy.

Directed addition, multiplication and division use 64-digit Decimal floor/ceiling
contexts. Correctly rounded half-even ln/exp/sqrt are expanded by adjacent
representable values. This relies on the Python Decimal/libmpdec implementation
and its documented arithmetic behavior: [Python 3.12 Decimal](https://docs.python.org/3.12/library/decimal.html)
and [Python 3.11 Decimal](https://docs.python.org/3.11/library/decimal.html).
There is no general real power operation. Exact fractions define partition
geometry and comparisons. The interval kernel, derivative rules and analytic
derivation remain reviewable trust assumptions, not a formal verification claim.

Earlier empirical Henry discrepancies, missing original source reduction and
unknown raw replicates are not resolved by this mathematical certificate. The
retained PR model can have a well bounded optimum and still describe water and
oxygen poorly. No reacting, multicomponent, kinetic or device claim follows.
