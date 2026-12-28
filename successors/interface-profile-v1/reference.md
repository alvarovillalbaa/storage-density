# The implicit regular-solution wall and its finite quantile widths

Keep the four accepted dimensionless regular-solution potentials and binodals
of [surface-energy-v1](../surface-energy-v1/reference.md). For each w>2,
a<h=1-a are equal global minima, W(c)=f_w(c)-f_w(a)>=0,
g(c)=sqrt(2W(c)), J=integral_a^h g(c)dc and epsilon=sqrt(b)/pi.
The energy below is RELATIVE energy on R:

    F_epsilon[c]=integral_R[W(c)+epsilon^2*c_x^2/2]dx.

Use bounded locally H1 fields with finite relative energy and limits a,h at
opposite infinities. No finite-domain mean constraint is imposed. This is a
new variational domain, not a solution of the parent's finite mean-constrained
Neumann problem. The integral of the unshifted bulk potential on R would
diverge; it is not the energy being minimized.

[Burch and Bazant2009,model equations1/2/5 and width discussion](https://arxiv.org/html/0906.3869v1)
were reopened on2026-11-22. Their gradient functional and regular-solution
chemical potential provide model context. No quoted numerical width,material
coefficient or surface reaction parameter is imported. The specific implicit
profile and quadrature bounds below are derived explicitly for this retained
dimensionless source model,without a novelty-priority claim.

## Existence,stationarity and global wall energy

For an increasing orientation define the exact inverse coordinate

    X(c)/epsilon=integral_(1/2)^c du/g(u),   a<c<h.

The accepted bulk-well curvature is k=f_w''(a)=1/[a(1-a)]-2w>0.
Taylor expansion gives g(a+t)/t→sqrt(k), and symmetry gives the same at h.
Thus X(c) tends to minus/plus infinity as c approaches a/h. Its derivative
is positive in between, so its inverse defines a unique smooth increasing
wall with c(0)=1/2. It obeys

    epsilon*c_x=g(c),
    epsilon^2*c_xx=g(c)*g'(c)=W'(c)=f_w'(c),
    epsilon^2*c_x^2/2=W(c).

It is therefore stationary with zero chemical potential, and its gradient
energy equals its excess bulk energy. Changing variable to composition gives
F_epsilon=epsilon*J,finite. For any competitor connecting the two wells,

    W+epsilon^2*c_x^2/2 >= epsilon*g(c)*|c_x|,
    integral_R g(c)*|c_x| >= |integral_a^h g(c)dc|=J.

The primitive chain rule on finite intervals followed by the binodal limits
proves the second inequality even for nonmonotone competitors. Equality
requires the first-order wall equation and a single orientation;ODE uniqueness
then gives uniqueness modulo translation. Coordinate reflection supplies the
opposite orientation. This is a global minimum within this infinite-line
connection class, not a complete set of finite-domain constrained minimizers.

## Width is defined by stated composition levels

Let d=h-a. At fraction q of the binodal composition gap the exact composition
is c_q=a+qd=(1-2q)a+q. For0<q<1/2 define

    ell_q/epsilon=I_q=integral_(a+qd)^(h-qd) dc/g(c).

Symmetry gives positions X(c_q)/epsilon=-I_q/2 and
X(c_(1-q))/epsilon=I_q/2. At the center both composition and coordinate
are exactly1/2and0. These are implicit exact levels,not numerical midpoint
initializations. The three registered widths span6.25..93.75percent,
12.5..87.5percent and25..75percent of the binodal composition gap.
They are not10..90percent widths. The pure-phase0..100percent width is infinite.

The source proves g is positive,increasing and concave on(a,1/2]. Hence
1/g is convex there: by differentiating, (1/g)''=(2(g')^2-g*g'')/g^3>=0.
On the source half-coordinate c=a+d*t/2,

    I_q=d*integral_(2q)^1 [1/g(a+d*t/2)]dt.

For a positive convex integrand, the midpoint rectangle is a lower bound and
the trapezoid is an upper bound on EACH complete cell. The registered dyadic
q values make2q an exact source cell boundary. All endpoints/midpoints are
reused from the complete four tapes;no new composition grid or profile fit
is introduced. Reciprocals are rounded outward before summation to keep
denominators bounded. All twelve width intervals must meet relative width1e-4.

## Tail,gradient and scaling identities

The asymptotic logarithmic growth rate near the lower well is
c_x/(c-a)→sqrt(k)/epsilon. The symmetric upper tail has the same decay rate.
Thus the model exponential tail length is epsilon/sqrt(k). The maximum
gradient occurs at c=1/2 and equals g(1/2)/epsilon. Increasing b rescales
both wall energy and quantile width by sqrt(b),while the maximum gradient
scales as1/sqrt(b). In particular

    F_epsilon*ell_q/epsilon^2=J*I_q

depends only on w and the stated q. These are dimensionless identities,not
calibrated material interface energies,lengths or kinetic rates.

The nontrivial wall never reaches a pure phase at finite x. Truncating it at
finite coordinates therefore gives nonzero endpoint slopes. It cannot be
declared an exact finite Neumann optimizer. If a stationary profile reached
a at a finite point with zero derivative,the smooth ODE uniqueness theorem
would force the constant a solution. Finite-domain minimizers can instead
have turning points strictly inside the binodals;their phase map stays open.

## Source joins and proof limits

All147source views and1470state labels remain. The60interior coexistence means
reference the corresponding potential's width cards;this is a same-potential
join,not a transfer of the wall into their finite inventory problems. All87
accepted uniform-global views retain their original result. The source180
finite-stiffness energy bounds and every failed/corrected study remain.

The primary uses old80bit source enclosures and112bit reciprocal rounding.
The auditor reconstructs every source node with independent192bit integer
log/root arithmetic and160bit reciprocal sums,without importing the new kernel.
Both share exact Fraction,source intervals,written wall theory and the convex
quadrature rule. There is no formal proof assistant or independent human or
physical review. No material coefficient,nm,temperature,mobility,seconds,
voltage,Wh/kg,pack improvement,native admission or operating authority follows.
