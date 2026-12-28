# Closed finite-domain gradient functional

The [parent](../regular-solution-v1/reference.md) defines a bulk mixing free
energy. This successor asks a separate finite-domain question at fixed inventory.
The source context is [Burch and Bazant (2009)](https://arxiv.org/html/0906.3869v1):
their gradient functional, variational boundary condition and closed-system
cosine modes motivate the model below. The paper also treats surface reactions;
those boundaries and results are excluded here. Its material coefficients and
length estimates are not used. This is a calculation of known continuum theory,
not a new physical discovery or a reproduction of the paper's figures.

## Explicit dimensionless model

Let s=y/L in [0,1], let 0<c<1 denote fractional site occupancy, and write

```
f(c) = c ln(c) + (1-c) ln(1-c) + w c(1-c)
E[c] = integral_0^1 [f(c) + b/(2 pi²) c_s²] ds
mu = f'(c) - b/pi² c_ss
c_theta = mu_ss/pi²,  c_s = mu_s = 0 at s=0,1.
```

b=(pi lambda/L)²>0 is the first-mode gradient stiffness; lambda² is the
gradient coefficient divided by the compatible thermal energy scale. We choose
exact rational b rather than approximating pi. Increasing b represents smaller
L relative to fixed lambda, or a larger gradient penalty at fixed L; it does not
identify which physical parameter changed. Constant positive effective mobility
is absorbed into theta. For normalized chemical potential and physical mobility
M, theta=M*pi²*t/L². The source's positive homogeneous mobility factor can be
absorbed at linearization; no nonlinear mobility model is imported. No physical
temperature, nanometers, seconds, voltage, site density or energy per mass is
assigned. E is dimensionless average free energy per site, not pack energy.

For smooth admissible fields, the boundary conditions give exactly
`d integral c ds / dtheta = [mu_s]/pi² = 0` and
`dE/dtheta = -integral(mu_s²)ds/pi² <= 0`. These are continuum identities,
not numerically integrated trajectories. Holding the mean fixed removes the
constant n=0 direction. Reservoir exchange, imposed current and surface energy
would change this problem.

## Complete local spectrum

Linearize about the uniform mean x. Neumann cosine modes cos(n*pi*s), n>=1,
span the mean-zero perturbations and satisfy both linearized boundaries. Put
`h=f''(x)=1/[x(1-x)]-2w`. Their Hessian factors and growth rates are

```
H_n = h + b*n²
sigma_n = -n²*H_n.
```

H_n strictly increases with n. Thus H_1<0 gives growth, H_1=0 gives a marginal
first mode, and H_1>0 gives decay of every mode. At larger n, exact zeros can
coexist with growing lower modes. Retain all nondecaying modes and the first
strictly decaying mode N. For every n>N, H_n>H_N>0; moreover
`sigma_(n+1)-sigma_n=-(2n+1)[h+b(2n²+2n+1)]<0` for n>=N. This proves the
infinite omitted tail decays faster than N, so all maximum-growth ties among
the retained modes are complete. A finite mode cutoff without this tail bound
would not suffice. The rates are per theta, not physical seconds.

For all possible means, set v=2w-b. If v>4, the exact open growing interval
has boundaries `(1-sqrt(1-4/v))/2` and its reflection. At v=4, only x=1/2 is
marginal; if v<4 every mean decays. Rational square-root enclosures on a 2^-80
lattice enclose these boundaries. Neither marginal endpoints nor zero mass
modes are silently called growing. This is the finite-domain spinodal of the
written linear model, not a finite-domain miscibility gap or nonlinear phase map.

## A sufficient global result and its limit

For every 0<c<1, f''(c)>=m=4-2w, with equality only at c=1/2. Taylor's integral
remainder implies, for c!=x,
`f(c)>f(x)+f'(x)(c-x)+(m/2)(c-x)²`. Its strictness follows because the segment
between distinct c and x has a positive-length subset away from 1/2.
For v=c-x with zero mean, the sharp Neumann Poincare inequality is
`integral v_s² >= pi² integral v²`. Combining them gives

```
E[c]-E[x] >= (4-2w+b)/2 * integral (c-x)².
```

For every nonuniform field, the integrated Taylor remainder is strictly
positive. Therefore b+4-2w>=0 certifies the unique global uniform minimum at
every fixed mean, including equality, even when a linear center mode is
marginal. The proof applies to admissible finite-energy fields with 0<c<1
almost everywhere; endpoint limits may be taken without assigning finite
endpoint chemical potentials. If the sufficient inequality fails, global
status remains NOT_DETERMINED. Linear decay alone does not prove global
optimality, metastability or a lower-energy phase-separated equilibrium.

## Explicit finite-amplitude trial energies

At mean 1/2 choose c=1/2+a*cos(pi*s), 0<a<=1/4. These fields keep composition
inside [1/4,3/4], conserve inventory and satisfy both boundaries. The convergent
logarithm series and exact even cosine moments give

```
DeltaE = (b/4-w/2)*a²
       + sum_(k>=1) binomial(2k,k)*a^(2k) / [2k(2k-1)].
```

After 16 positive entropy terms, bound the tail by
`(4a²)^17/[34*33*(1-4a²)]`, using binomial(2k,k)<=4^k. All arithmetic is
rational. A strictly negative upper bound supplies one lower-energy admissible
field, not a stationary solution, global optimizer, kinetic path or nucleation
barrier. A positive lower bound excludes only this chosen trial. The independent
audit sums 17 terms by a separate term recurrence and bounds the next-term
tail; its tighter enclosure must lie inside the primary interval.

The grid is seven inherited authored interactions, 21 means, ten b cards and
four center amplitudes: 70 continuous profiles, 1,470 modal cases and 280 energy
trials. No equilibrium voltage, finite-rest source curve, actual material,
calibrated gradient energy, operating current or pack response is inferred.
Elastic strain, anisotropy, surface/reaction physics, nonlinear dynamics and
independent physical validation remain open.
