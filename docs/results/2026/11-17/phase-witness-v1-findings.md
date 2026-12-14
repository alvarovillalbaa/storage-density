# Constructive phase-instability witnesses in the authored PR mixture

The new [phase-witness-v1](../../../../successors/phase-witness-v1/README.md)
finds **21 feasible two-phase splits with lower Gibbs energy** in 483 screens.
Selecting the lowest-G density root at one composition therefore does not
establish global phase stability. This is a constructive result within the
authored Peng–Robinson model; no globally optimized flash or measured phase
equilibrium is claimed.

## Registered scope and result

The [frozen protocol](../../../../successors/phase-witness-v1/protocol.json)
retains three temperatures (500, 700, 1000 K), seven inherited interaction
cards and the earlier 10 kPa, 100 kPa and 1 MPa anchors. It explicitly adds
3 and 5 MPa in this successor only. Four bulk recipes give 420 screens;
the 63 preserved prior stationary candidates give another 63. Those prior
candidates retain their original compositions and pressures. The new bulk
recipes are prescribed inputs, not new reaction-equilibrium solutions.

All physical cubic roots are retained. The reference selects minimum Gibbs
among mechanically stable roots at the same composition, without a dilute-root
filter. Nine daughter compositions are sampled, plus each prior candidate's
own composition where applicable. The captured calculation contains 1,113
unique EOS states, 4,914 stable-root trial views and 105 finite split attempts.
The [screen table](phase-witness-screens.csv) exposes every classification;
the [split table](phase-witness-splits.csv) preserves every attempted lever rule.

All 21 witnesses occur at 500 K: seven at 3 MPa for bulk recipe extent 0.99,
and fourteen at 5 MPa for extents 0.9 and 0.99, across all seven cards.
The other **462 screens have no witness in the registered finite trial set**.
That outcome does not certify stability. All 63 prior stationary candidates
fall in this latter group; their earlier conditional interpretation remains.

## A concrete counterexample

At 500 K and 5 MPa, with zero binary interactions and mole fractions
`z = (2/21, 1/21, 6/7)` in H2/O2/H2O order, the reference selects the largest
root, `Z = 0.837854448`. It already has lower Gibbs than the other mechanically
stable root at that same composition. Nevertheless, a pure-water daughter
with `Z = 0.031974503` and the following molar split has lower total Gibbs:

| Quantity | Exact value |
| --- | --- |
| Daughter mole fraction of feed, beta | 3/35 |
| Daughter composition, y | (0, 0, 1) |
| Complement composition, r | (5/48, 5/96, 27/32) |
| Species lever rule | z = beta y + (1 − beta) r |

The calculated change is **−0.0306278080 RT per mole of feed**, or
**−127.326882 J/mol feed** using the frozen gas constant. Beta is a molar
fraction, not a volume fraction. This is one feasible lower-G split, not the
equilibrium phase fraction or optimum daughter composition. Exact species
conservation cancels standard chemical-potential and common-pressure terms
from this comparison; it also closes H/O atoms and the source-mass ledger.

## Verification and retained evidence

The primary route uses closed fugacity expressions and roots of the Z cubic.
The [independent audit](../../../../successors/phase-witness-v1/results/independent.json)
instead isolates all physical-volume polynomial roots and differentiates
extensive Helmholtz energy for chemical potentials, pressure and Gibbs.
Both share the disclosed EOS parameters, mixing assumptions and frozen
Helmholtz primitive. All **28,584 independent checks pass**. The maximum scaled
TPD and finite-G disagreements are below 4.6e−61 and 4.7e−63 respectively;
these quantify numerical agreement, not physical accuracy.

[Exact readback](phase-witness-exact-levers.json) passes 840 rational predicates
over all 105 splits. [Six forged results are denied](phase-witness-forgeries.json),
including an omitted root, false root selection, altered split energy/weight,
a false global-stability claim and a missing prior screen.
[Primary and independent reports replay byte for byte](phase-witness-replay.json)
on existing Python 3.12 and 3.11. Nine new development tests pass on each.
[Native checks](phase-witness-native-checks.json) also retain 25 legacy tests,
824 pilot/main attempts, 816 independent pack ledgers and 31 legacy envelopes.
The [new FND check](phase-witness-fnd.json) admits one integrity envelope and
denies three tamper variants; FND does not validate the physics.
The [owner receipt](phase-witness-verification.json) binds local source and evidence.

## Limits and next question

The ±0.05 pair interactions and 3/5 MPa extension are authored sensitivities,
not calibrated fits, uncertainty intervals or an operating envelope. The trial
set and five finite phase fractions do not optimize compositions or certify
global minima. There is no reaction/phase-coupled flash, additional species,
kinetics, adiabatic path, measured mixture validation or device-performance claim.
The pure-reservoir/AE03 studies and denied measured-cell validation split remain
unchanged. A meaningful successor can solve a composition-varying phase split
with independent stationarity and global-bound diagnostics; physical validation
requires separate mixture-property evidence. Source export and fresh installation
remain deferred under the failed storage reserve; no dependency was installed.
