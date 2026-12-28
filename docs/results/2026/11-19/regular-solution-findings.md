# EN02: bulk phase equilibrium changes the voltage interpretation

The locally frozen regular-solution study retains seven authored interaction
profiles, 707 composition states and 252 reversible-work segments. Of the sampled
states, 292 prefer a bulk two-phase mixture; 76 of those still have positive
homogeneous curvature. Thus local curvature alone would miss their lower global
free energy. Four center-composition cases have identical zero homogeneous and
equilibrium reduced potential despite a positive free-energy gap. A single
voltage anchor cannot establish the phase state in this model.

The [protocol](../../../../successors/regular-solution-v1/protocol.json),
[inputs](../../../../successors/regular-solution-v1/inputs.json),
[derivation](../../../../successors/regular-solution-v1/reference.md) and
[source review](../../../../successors/regular-solution-v1/source-review.json)
were locally frozen before the complete matrix. This is a generic theoretical
reference, without a selected physical chemistry, fitted OCV/SOC map, new cell
measurement or pack-energy prediction. All older voltage fits and failures
remain unchanged.

## From homogeneous free energy to equilibrium

The normalized homogeneous mixing energy is
`f=x ln(x)+(1−x)ln(1−x)+w x(1−x)`, where x is fractional site occupancy and
w=Omega/(RT). Its derivative is reduced chemical potential; the reported
reduced voltage is `F(V−Vref)/(RT)=−f'`. Temperature, interaction energy,
reference voltage, site inventory and counterelectrode are unspecified.

For w≤2, f is globally convex. The zero curvature at w=2,x=1/2 does not imply
a two-phase region. For w>2, the unique lower off-center root a of f'=0 and
its reflection1−a are equal global minima. The greatest convex minorant equals
f outside[a,1−a] and the common minimum inside. The written global argument
uses derivative signs and convexity; the 101 sampled compositions per profile
are illustrations, without serving as the global stability proof.

| w | Lower coexistence composition a, outward | Upper coexistence composition 1−a, outward | Sampled two-phase states | Positive curvature yet positive global gap |
|---|---|---|---|---|
| 201/100 | [0.43903694, 0.43903695] | [0.56096305, 0.56096306] | 13 | 6 |
| 3 | [0.07072018, 0.07072019] | [0.92927981, 0.92927982] | 85 | 28 |
| 4 | [0.02124798, 0.02124799] | [0.97875201, 0.97875202] | 95 | 24 |
| 6 | [0.00254923, 0.00254924] | [0.99745076, 0.99745077] | 99 | 18 |

The other three profiles,w=0,1,2,retain101homogeneous-equilibrium states each.
All root brackets are narrower than2^-40 in composition; exact bounds and
all164bisection queries remain in the study. The
[profile table](regular-solution-profiles.csv) displays bounds outward to eight
places and retains the convex profiles as well.

Inside coexistence the low-occupancy phase fraction is
`lambda=(1−a−x)/(1−2a)`. The same a determines both phase endpoints, preserving
`lambda a+(1−lambda)(1−a)=x`. All584exact endpoint lever identities pass.
These are fractions of one site inventory, without adding capacity by counting
phase alternatives as separate storage assets.

The equilibrium reduced potential is exactly zero on the plateau. Homogeneous
curvature is negative in216sampled states, positive in490and zero in one.
The76positive-curvature states with a positive global gap are homogeneous
metastable states in this bulk free-energy sense. No nucleation rate, residence
time or kinetic stability is predicted. At x=1/2 in each of the four nonconvex
profiles, homogeneous and equilibrium potential agree while their free energies
differ; equal point voltages do not establish equal thermodynamic states.

## Reversible shape work and exact cancellations

With N mol of sites, reversible electrical work under the stated insertion
convention has the identity
`W=N F Vref(x2−x1)−N RT[f(x2)−f(x1)]`.
Only the normalized shape term `−Delta f` is evaluated. The equilibrium-minus-
homogeneous change equals `gap(x2)−gap(x1)`, where gap=f−f_hull.

Across252registered segments, that shape-work change is positive in48,
negative in48and exactly zero in156. Shared plateau values, reflection symmetry
and zero outside gaps are cancelled algebraically. Treating the same uncertain
minimum-energy reference as independent at two endpoints would invent a nonzero
interval for an exact zero. All seven formal0→1windows have zero shape work
under both descriptions because their endpoint free-energy limits agree.
Endpoint chemical potentials are singular; no finite endpoint voltage or
finite-cutoff usable capacity is assigned.

These changes compare different assumed homogeneous/equilibrium endpoint states.
They are not efficiency improvements or dissipative losses. This reversible
bulk model has no hysteresis. Unknown Vref,N,temperature,molar volume and physical
cutoffs prevent full-cell voltage, delivered Wh, Wh/kg or chemistry rankings.
The [state table](regular-solution-states.csv) and
[work table](regular-solution-work.csv) retain every interval and zero identity.

## Verification, metadata correction and scope

The primary uses exact rational logarithm enclosures from binary range reduction
and a32term positive series. Its root queries retain certified signs. The
minimum free energy is enclosed using a midpoint value and a bound on absolute
derivative over the root bracket, rather than substituting a bracket endpoint.
Spinodals use rational square-root enclosures. Nonzero stored bounds include an
explicit outward guard cell; analytic zeros remain exact.

The audit imports no primary physics or study code. It solves four off-center
roots using magnetization and Decimal100, then uses a different rational
Mercator logarithm with3/2range reduction to certify16root endpoints and bound
the minimum energy. It verifies all164root queries,707states,584lever identities
and252work records through independent arithmetic and exact identities. The
global convex-envelope argument remains authored mathematics, without a formal
proof-assistant or physical confidence-interval claim.

Study and audit replay byte-for-byte in Python3.11and3.12, four phase replays.
Twenty-four exposed algebra/domain controls pass per runtime; twelve complete-
report corruptions are refused. Five original FND envelopes pass structural
and payload checks, but their unit labels named normalization scales rather
than dimensionless units. The [version1.0.1unit declaration](regular-solution-normalized-units-v1.0.1.json)
retains them and supplies five corrected envelopes with unit1 for every reduced
quantity. Scientific freezes,payloads and results are unchanged. Original and
corrected checks retain15payload/structure plus15unit/payload tamper refusals.

Native25-test suites pass in both runtimes. Native replay accounts for8pilot
and816main attempts; independent Decimal accounting checks all816main rows,
with632feasible and184infeasible outcomes unchanged. The31native FND records
and exact historical report reproduction pass. The
[verification receipt](regular-solution-verification.json) records scientific
and workspace preservation, including every prior exposed-cell outcome.

[Burch and Bazant2009,equation5](https://arxiv.org/html/0906.3869v1)
supplies the regular-solution model form within a richer intercalation theory.
Its finite-size/gradient treatment and
[Bai,Cogswell and Bazant2011](https://arxiv.org/abs/1108.2326)
on current-dependent phase behavior identify effects deliberately absent here.
No published material parameter, particle size, empirical curve or current
threshold is imported. Macroscopic coexistence with zero interfacial,elastic
and surface energy must not be assigned directly to nanoparticles or a loaded
cell. This is a known theoretical framework, without a novelty claim for the
regular-solution mechanism itself.

The next requirement is compatible equilibrium/composition data, reference and
site-inventory calibration, microstructure and uncertainty before material
inference or coupling to measured voltage, thermal, degradation or pack models.
All400previously exposed discharge records remain exposed; none becomes a new
holdout. Storage Guard still gates installations and copied source-export/fresh-
install proof. No hardware,publication,recovered-laptop merge or operating
authority was created. The wider research goal remains active.
