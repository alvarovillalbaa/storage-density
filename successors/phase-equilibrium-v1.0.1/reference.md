# Nonreacting two-phase stationarity and its proof boundary

Sources inspected on 2026-11-17:

- Michael Adewumi's Penn State course [objective-function derivation](https://courses.ems.psu.edu/png520/m13_p2.html)
  supplies the component balances, K=y/x and Rachford–Rice equation. Its
  displayed derivative (13.4) omits the leading minus sign while the accompanying
  text describes a decreasing function. Direct differentiation gives
  `F'(beta)=-sum z_i(K_i-1)^2/[1+beta(K_i-1)]^2`. Positive K keeps denominators
  positive on the physical 0..1 interval; an interior bracket is required here.
- The same author's [initial-K discussion](https://courses.ems.psu.edu/png520/m13_p4.html)
  supplies Wilson's expression. It initializes iteration only; final K comes
  from the composition-dependent PR fugacity equality, not that correlation.
- Hua, Brennecke and Stadtherr's [1997 author manuscript](https://academicweb.nd.edu/~markst/zm97a.pdf),
  abstract and sections1–2, explains why stationary points and finite or
  initialization-dependent searches cannot establish global phase stability.
  Its interval-global method is not implemented in this successor.

No numerical observations are taken from these sources. Their hydrocarbon
teaching examples do not calibrate the authored H2/O2/H2O model. The frozen
source contracts retain original PR parameters, binary-interaction cards and
the21 exposed finite-split witnesses. The species labels remain inherited from
the gas references; a selected dense root is not measured liquid-water evidence.

## Primary equations

For one mole of feed z, vapor fraction beta and K=y/x,
`x_i=z_i/[1+beta(K_i-1)]`, `y_i=K_i*x_i` and
`sum z_i(K_i-1)/[1+beta(K_i-1)]=0`.
The outer system is `ln K_i=ln phi_i(L)-ln phi_i(V)`.
Dense and dilute roots refer to the smallest/largest mechanically stable
physical volumes at their respective compositions. Raw rational phase amounts
are serialized; the second phase is the exact species complement, so amounts,
H/O atoms and any coherent component-mass ledger close without tolerance.
Standard chemical potentials and common-pressure ideal terms cancel because
each species is conserved. Gibbs differences are per RT per mole of feed.

## Independent derivation

Let l be the three liquid amounts and v=z-l. The independent objective is
`G(l)=G_L(T,P,l)+G_V(T,P,z-l)`. Its gradient is `mu_L-mu_V`.
Second-order automatic differentiation of the extensive ideal-plus-residual
Helmholtz function gives A_nn, A_nV and A_VV at the independently solved volume.
Eliminating dV through dP=0 gives the Schur complement
`H_G=A_nn-A_nV*A_Vn/A_VV`. The objective Hessian is H_L+H_V.
Newton uses a positive Cholesky factor and a feasibility-preserving Gibbs
descent line search. Component amounts, equations, seeds and volume solver
differ from the primary route. Finite differences of the independent gradient
check the new second-derivative implementation at every captured candidate.

Positive local curvature, equal chemical potentials, lower G than a previous
feasible split and nonnegative TPD at finitely many trial compositions remain
local/numerical evidence. They neither exhaust the continuum simplex nor rule
out another phase or a lower global minimum. The recorded finite diagnostic
retains negative findings rather than converting them into convergence failure.
Experimental mixture calibration, reactive phase equilibrium and operating
qualification remain separate questions.
