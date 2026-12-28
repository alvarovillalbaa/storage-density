# Bulk regular-solution equilibrium and reversible electrode shape work

The [pack SDK](../../docs/references/model.md) remains an invented accounting
model. Its exposed charge-trend fits do not identify physical OCV, composition,
site inventory or chemical energy. This separate theoretical study adds a bulk
thermodynamic reference, without replacing that SDK or fitting a NASA cell.

[Burch and Bazant2009, equation5](https://arxiv.org/html/0906.3869v1)
uses a regular-solution homogeneous mixing free energy within a richer
intercalation model. We study its dimensionless bulk part only:

```
f_w(x) = x*ln(x)+(1-x)*ln(1-x)+w*x*(1-x)
mu/(RT) = f'_w = ln(x/(1-x))+w*(1-2*x)
f''_w = 1/(x*(1-x))-2*w.
```

x is fractional site occupancy and w=Omega/(RT) is authored. The endpoints
have finite limits f(0)=f(1)=0 but singular chemical potentials. They occur
only in free-energy work integrals, without a finite endpoint voltage. No
temperature, reference voltage, site count or material coefficient is imported.

## Global convex envelope, rather than a sampled stability test

For0<=w<=2, x*(1-x)<=1/4 implies f''>=4-2w>=0. At w=2 the isolated zero
curvature at x=1/2 does not destroy convexity. No two-phase hull is substituted.

Forw>2 the curvature zeros are
`s_minus=(1-sqrt(1-2/w))/2`, `s_plus=1-s_minus`. The derivative increases from
minus infinity to a positive local maximum on(0,s_minus), decreases to zero
at1/2, and follows the reflected behavior on the other half. Thus exactly one
off-center lower root a of f'=0 lies in(0,s_minus), and1-a is its reflection.
The two are equal global minima, by symmetry and the derivative signs.

Define f_hull=f outside[a,1-a], and f_hull=f(a) inside. This function is convex:
outside second derivative is positive and slopes join the central zero slope
continuously. It lies below f. Any convex minorant cannot exceed the chord
joining the two equal minima inside the interval and cannot exceed f outside.
Therefore this is the greatest convex minorant on the entire[0,1]. The proof
uses the global derivative structure; a finite composition grid alone would
not establish global stability.

The same symmetry makes the common-tangent chemical potential zero. Within
coexistence, the low-occupancy phase fraction is
`lambda=(1-a-x)/(1-2*a)`, and the high-occupancy fraction is1-lambda.
Using the same a in both endpoints gives the exact identity
`lambda*a+(1-lambda)*(1-a)=x`. Fraction bounds come from the two rational
endpoints of a's bracket; their monotonicity follows from
`d(lambda)/da=(1-2*x)/(1-2*a)^2`. These are fractions of a fixed site inventory,
without adding storage capacity by counting phase alternatives as assets.

## Reduced voltage and reversible work

For a one-electron insertion convention with an unspecified reference,
`V=Vref-(RT/F)*f'`. The reported reduced voltage is `(F/RT)*(V-Vref)=-f'`.
Convexification gives a flat reduced equilibrium potential inside the coexistence
interval and the homogeneous derivative outside. This is not finite-current
terminal voltage, a two-electrode full-cell prediction or a calibrated OCV map.

For N mol of sites, reversible electrical work along increasing occupancy has
the identity `W=N*F*Vref*(x2-x1)-N*RT*(f(x2)-f(x1))`. We report only the
dimensionless shape contribution `-Delta f`, and its convexified counterpart.
Their difference is `gap(x2)-gap(x1)`, where gap=f-f_hull. Shared plateau values,
reflection symmetry and zero outside gaps cancel exactly. Subtracting correlated
minimum-energy intervals as if independent would invent nonzero uncertainty.

Different homogeneous/equilibrium shape work reflects different assumed
endpoint states. It is not an efficiency gain, delivered pack Wh or a hysteresis
loss. The reversible model has no kinetic hysteresis or dissipation. Vref,N,
temperature, molar volume, counterelectrode, initial state and physical cutoffs
are all absent; energy density cannot be inferred.

## Numerical certificates and physical boundary

The primary logarithm uses binary range reduction and32positive atanh terms,
with an exact geometric-tail upper bound. Off-center roots retain all rational
bisection queries. Minimum energy is not the energy at a bracket endpoint:
the midpoint value and an absolute derivative bound M certify
`f(mid)-M*half_width <= f(a) <= f(mid)`. Spinodals use rational square-root
enclosures. Stored nonzero intervals have one outward guard cell per side;
analytic zeros remain exact.

The independent audit uses magnetization m=1-2a, solving
`ln((1+m)/(1-m))=w*m` in Decimal100. A separate alternating Mercator logarithm
with3/2range reduction certifies final bracket endpoint signs and minimum-energy
containment with rational arithmetic. It independently checks every root query,
state, lever identity and work segment using Decimal100 and exact symmetries.
These are arithmetic/model checks, not formal verification or empirical error
coverage.

The macroscopic hull neglects interfacial energy, coherency strain, particle
geometry, surface effects and kinetics. [Burch and Bazant2009](https://arxiv.org/abs/0906.3869)
studies finite-size changes to miscibility/spinodal gaps, while
[Bai,Cogswell and Bazant2011](https://arxiv.org/abs/1108.2326)
studies finite-current suppression. Neither result is reproduced or validated
here. No published LiFePO4 coefficient, specific particle size, current threshold
or measured curve is imported. Applying this generic model to a material requires
compatible equilibrium data, composition/reference calibration, microstructure,
uncertainty and separated validation, before any pack/thermal/lifetime coupling.
