# Two-phase stationary candidates beyond finite split witnesses

The [corrective phase-equilibrium successor](../../../../successors/phase-equilibrium-v1.0.1/README.md)
recovers **21 composition-varying, nonreacting two-phase stationary candidates**
for all 21 exposed lower-G split cases. Each conserves every species exactly,
matches chemical potentials between phases and has positive numerical local
Gibbs curvature. Two independently initialized numerical routes agree.
This advances the earlier constructive witnesses to local stationary solutions;
global stability, uniqueness and physical accuracy remain unproved.

## A resolved model example

At 500 K/5 MPa, zero interactions and bulk recipe extent0.9, the two phases
have the following mole fractions in the inherited H2/O2/H2O model:

| Quantity | Dense branch | Dilute branch |
| --- | ---: | ---: |
| Molar fraction of total feed | 0.6639400512 | 0.3360599488 |
| H2 mole fraction | 0.0006581821 | 0.2820958051 |
| O2 mole fraction | 0.0005348656 | 0.1406413621 |
| H2O mole fraction | 0.9988069524 | 0.5772628328 |
| Compressibility Z | 0.0320052025 | 0.9262121628 |

Relative to the homogeneous minimum-G root at the bulk composition, the
calculated Gibbs change is **−0.1696022644 RT per mole of feed**, or
**−705.075843 J/mol feed** using the frozen gas constant. The earlier single
finite witness gave −127.326882 J/mol feed. These compare feasible states
within one model and one species inventory; neither number is delivered
electrical energy, efficiency or a device-performance improvement.

The other zero-interaction cases illustrate the effect of bulk inventory:

| Pressure | Bulk extent label | Dense molar fraction | Delta G, J/mol feed |
| --- | ---: | ---: | ---: |
| 3 MPa | 0.99 | 0.8505890481 | −213.143009 |
| 5 MPa | 0.9 | 0.6639400512 | −705.075843 |
| 5 MPa | 0.99 | 0.9674153581 | −98.249240 |

The [21-row table](phase-equilibrium-candidates.csv) retains every card and
candidate. The [raw study](../../../../successors/phase-equilibrium-v1.0.1/results/study.json)
stores exact rational phase amounts and compositions; printed decimals above
are rounded for reading. Phase fractions are molar, not volume fractions.
Species conservation cancels common-pressure and standard chemical-potential
terms from the Gibbs comparison. No chemical reaction equilibrium is imposed.

## Distinct numerical routes and diagnostics

The primary route solves fugacity equalities in three log-K variables, with
an interior Rachford–Rice balance for vapor amount and a safeguarded Z-cubic
root calculation. The independent route minimizes total Gibbs in three liquid
component amounts. It uses physical-volume polynomial roots and second-order
extensive Helmholtz derivatives, eliminates volume through the fixed-pressure
Schur complement, and obtains descent steps from a Cholesky factor. Both
share the disclosed PR parameters, quadratic mixing assumptions and residual
Helmholtz primitive; this is implementation independence within the same model.

The [independent audit](../../../../successors/phase-equilibrium-v1.0.1/results/independent.json)
passes **11,563 checks**. The maximum liquid-amount disagreement is below
6.0e−45 mol per mole of feed. The new Hessian agrees with finite differences
to a maximum scaled difference below6.5e−31. The largest primary chemical-
potential mismatch is below6.6e−52 RT. Such precision concerns arithmetic,
not physical metrology or EOS accuracy.

A registered 91-node simplex lattice, inherited daughter compositions and both
candidate endpoints give **2,058 composition views and 2,450 physical-root
views**, with 1,386 unique independently recomputed grid states. No mechanically
stable sampled root has TPD below the −1e−12 diagnostic margin. A finite grid
cannot exclude a negative region elsewhere or an additional phase. Positive
curvature at a numerical point is a local diagnostic, not an interval proof.

[Raw rational readback](phase-equilibrium-correction-and-exact-balances.json)
passes336 predicates for species, phase amounts/compositions, H/O atoms and
the inherited coherent mass ledger. [Six forged studies](phase-equilibrium-forgeries.json)
are denied. [Eight byte-exact replays](phase-equilibrium-replay.json) cover both
versions' primary/audit reports on existing Python3.12 and3.11, preserving31
frozen source/first-output files. New tests pass9 cases per runtime for v1 and
10 for v1.0.1. [Native verification](phase-equilibrium-native-checks-corrected.json)
passes25 legacy tests,824 attempts,816 independent pack ledgers and31 legacy
FND envelopes. [One new envelope](phase-equilibrium-fnd.json) passes integrity
checks and three tamper denials; FND does not validate the physics.

## Preserved failure and correction

Original [v1](../../../../successors/phase-equilibrium-v1/README.md) retains14
candidates and seven initial Wilson-K failures. Its first audit remains
**FAIL**. Wilson did not bracket an interior Rachford–Rice solution for the
water-rich5MPa cases; this was an initialization failure, not a phase-stability
finding. The [versioned deviation](../../../../successors/phase-equilibrium-v1.0.1/deviation.md)
adds a bounded deterministic contrast expansion to the initial K only.
All21 physical inputs, gates and diagnostic grids remain identical; the
independent solver and audit files are byte-identical. The original14 successes
retain exact numerical/diagnostic parity. Reused cases are corrective replay,
not independent confirmation. No first output was overwritten.

The first native-verifier wrapper also omitted the sibling FND source from
PYTHONPATH. Its [failed import receipt](phase-equilibrium-native-checks.json)
is retained; the corrected wrapper uses existing source/dependencies and passes.

## Remaining research boundary

The original PR interaction cards and pressure anchors remain authored; no
mixture, liquid-property or solubility measurements calibrate these phase
compositions. Dense/dilute labels denote mathematical roots. Reaction/phase-
coupled equilibrium, other species, adiabatic paths, kinetics and installed
devices remain separate. A global phase certificate would require a continuum
bound or exhaustive stationary-point analysis beyond this finite diagnostic.
Measured mixture-property evidence is independently necessary for physical
claims. Source export/fresh installation remain storage-gated. The
[owner receipt](phase-equilibrium-verification.json) records the local proof boundary.
