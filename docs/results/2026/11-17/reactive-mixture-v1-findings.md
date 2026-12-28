# Conditional reactive-mixture reference

The [new successor](../../../../successors/reactive-mixture-v1/README.md)
adds one homogeneous H2/O2/H2O mixture to the exposed separate-reservoir
chemical references. It retains99 fixed-composition states,63 PR stationary
candidates and9 ideal controls. The first independent audit passes3,749 checks,
with no retained solver failures. This is a model-form sensitivity using
authored interactions,not fitted mixture data or measured storage performance.

## Boundary and new calculation

The closed parcel starts with2mol H2 and1mol O2. At reaction extent xi,
n=(2(1-xi),1-xi,2xi),with only these three species and one homogeneous reaction
coordinate. External reservoirs hold T and total P fixed. This is neither an
adiabatic trajectory nor a reaction-kinetics model. Mixture chemical potentials
use activities x_i*P/P0*phi_i at P0=100000Pa,including ideal mixing entropy.
Three separate pure reservoirs at partial pressures would define another boundary.

Pure PR parameters and coherent NIST Shomate anchors remain pinned. Quadratic
a/linear b mixing adds zero and six one-pair-at-a-time interaction cards:
k_H2,O2,k_H2,H2O,k_O2,H2O each at+-0.05,others zero. These are invented
sensitivities,not confidence intervals or identified mixture parameters.
The [derivation](../../../../successors/reactive-mixture-v1/reference.md)
links the primary NIST/IDAES thermodynamic formulas and records the independent
extensive-Helmholtz route. No IDAES or Cantera package is installed or executed.

Every state retains all physical cubic roots. Admission requires the largest
Z>0.5 root,negative dp/dv and minimum Gibbs among stable roots at that
composition. This does not test global tangent-plane or phase-split stability.
The candidates remain conditional homogeneous stationary equilibria,not certified
global or multiphase equilibria. Other chemical species and radical reactions
are absent;no operating or device conclusion follows.

## Results and scale

The interaction-zero card gives the following unreacted fractions at1MPa:

| T,K | Ideal depletion | PR depletion | Relative change |
|---|---:|---:|---:|
| 500 | 3.245269e-16 | 3.070378e-16 | -5.3891% |
| 700 | 2.395308e-11 | 2.345262e-11 | -2.0893% |
| 1000 | 1.149602e-7 | 1.141560e-7 | -0.6996% |

The depletion is delta=1-xi,so these relative changes affect tiny residual
amounts rather than representing comparable gains in conversion or delivered
energy. Across the nine interaction-zero T/P anchors,the unreacted fraction
ranges from3.0704e-16 to5.3356e-7. It is retained explicitly rather than rounded
to zero or described as exact complete conversion.

Across the six authored interaction perturbations,the largest absolute relative
depletion change from the corresponding zero-interaction case is0.05214%.
This narrow tested spread does not bound model error or identify real interactions.
Water association,hydrogen mixture accuracy and source-property uncertainties
remain unresolved. Absolute parcel Gibbs values use the stated chemical reference;
they are not delivered energy or an installed-system energy density.

The [63-row equilibrium CSV](reactive-mixture-equilibria.csv) retains PR and
ideal depletion,interaction changes,affinity and parcel G. The
[99-row fixed-state CSV](reactive-mixture-fixed-states.csv) retains partial
fugacity coefficients,Z,residual h/s/g,affinity and every root count.

## Independent evidence

Primary Decimal90 calculations use closed partial-fugacity/departure formulas
and bracket dG/dxi=0 in log-depletion. Independent Decimal110 calculations use
physical-volume Newton plus quadratic deflation,then differentiate extensive
residual Helmholtz in three amounts,V and T. This checks partial chemical
potentials,pressure and entropy/enthalpy without importing the primary evaluator.
Direct total-G golden-section minimization independently recovers the candidates.
The ideal control also solves its separate depletion cubic.

The largest relative PR depletion disagreement is2.488e-30;the ideal-cubic
disagreement is4.151e-33. Chemical/fugacity/energy and root checks pass the
prespecified1e-24 arithmetic gate. All recorded local Gibbs neighbor differences
are positive;these sampled diagnostics are not a global-minimum theorem.

Full finite-decimal species amounts are serialized without truncation. The
[exact readback](reactive-mixture-exact-atoms.json) passes684 rational H/O,
total-amount and source-molar-mass identities on all171 parcels,including
the nine ideal controls. A development-only atom-rounding failure was corrected
before sealing by preserving exact finite-decimal stoichiometry;its provenance
remains in development.json.

[Six registered forgeries](reactive-mixture-forgeries.json) are denied,covering
partial fugacity,zeroed depletion,omitted roots,atom metadata,coverage and false
measured-interaction claims. [Replay evidence](reactive-mixture-replay.json)
preserves first primary/audit bytes and stage hashes,bytes and string-valued
nanosecond mtimes on Python3.12/3.11. Ten development fixtures pass per runtime.

The [native checks](reactive-mixture-native-checks.json) pass25 legacy tests,
824 pilot/main replays,816 independent pack ledgers,31 legacy FND envelopes
and exact report reproduction. The [new FND check](reactive-mixture-fnd.json)
passes one envelope and three tamper denials on existing3.12 only;it verifies
interchange/raw payload integrity,not chemistry. The
[canonical owner receipt](reactive-mixture-verification.json) binds the evidence.

## Remaining boundary

No global phase-stability proof,complete-species chemistry,kinetics,adiabatic
balance,device efficiency,installed storage performance or empirical calibration
is supplied. Earlier pure-reservoir PR/AE03 work and first outcomes retain
their original meanings. The measured-cell duplicate and denied validation split
are also unchanged;this reference does not calibrate that pack model.

Storage Guard reports15.8GiB free versus34GiB required. Existing runtimes are
reused without installation. Source export/fresh-install acceptance remains
deferred. There are no new commits,branches,pushes or PRs,and no recovered
laptop source is inspected or merged. A next thermodynamic question is global
mixture phase stability;physical mixture inference separately requires sourced
interaction/measurement data with declared conditions and uncertainty.
