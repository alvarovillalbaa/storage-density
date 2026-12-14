# External Henry reference exposes substantial PR mixture disagreement

**41 of 42 comparisons fall outside the preregistered descriptive 20% reference
screen.** The [Henry successor](../../../../successors/henry-comparison-v1/README.md)
compares inherited PR trace-gas predictions with IAPWS G7-04, without changing
parameters. All six zero-interaction predictions underestimate the published
Henry correlation. Numerical reproduction succeeds; physical qualification
does not follow from that success.

## Matched observable and numerical result

The [official IAPWS source](https://iapws.org/technical-guidance/release/HenGuide)
and [retained PDF](../../../../successors/henry-comparison-v1/sources/HenGuide.pdf)
define an infinite-dilution, pure-water-saturation reference. We compare the
same quantity and pressure: kH=lim(f_solute/x_solute), in Pa. No ideal-vapor
assumption converts pressure into fugacity. The three imposed saturation
pressures are 2.639223, 6.117184 and 12.344837 MPa at 500, 550 and 600 K respectively.
All anchors lie within the selected published fitted temperature ranges.

The zero-interaction card gives:

| T, K | Solute | IAPWS kH, GPa | PR kH, GPa | Relative PR error |
| --- | --- | ---: | ---: | ---: |
| 500 | H2 | 2.861482 | 2.265487 | −20.828% |
| 500 | O2 | 3.199571 | 1.342080 | −58.054% |
| 550 | H2 | 1.675405 | 1.010631 | −39.678% |
| 550 | O2 | 1.884219 | 0.704511 | −62.610% |
| 600 | H2 | 0.831237 | 0.436807 | −47.451% |
| 600 | O2 | 0.972752 | 0.343281 | −64.710% |

The [complete table](henry-comparison-results.csv) preserves all seven authored
interaction cards. Signed errors span −67.20% to −14.33%; only the 500 K H2 card
with H2-water interaction +0.05 falls within 20%. That card was not selected or
fitted as a replacement. There are six distinct external correlation values,
not 42 independent measurements. The [numerical summary](henry-comparison-numerical-summary.json)
retains all counts and disagreements. A lower Henry constant implies higher
infinite-dilution solubility at the same solute fugacity; it is not a storage
energy or device-performance advantage.

## What was verified

The [frozen protocol](../../../../successors/henry-comparison-v1/protocol.json)
registered the matrix and 20% descriptive screen before calculation. The
[source audit](../../../../successors/henry-comparison-v1/source-audit.json)
records the official PDF hash and visual inspection of pages 2, 3, 6, 8. Eight
public program checks reproduce the source's printed ln(kH/1GPa) rounding;
those reused checks are software verification, not new experimental evidence.

The [independent audit](../../../../successors/henry-comparison-v1/results/independent.json)
passes **1,448 numerical checks**. It uses a distinct correlation evaluation,
physical-volume root isolation and extensive residual Helmholtz derivatives
for absent solutes. The primary route uses fractional powers, Z roots and
closed infinite-dilution fugacity expressions. They share coefficients and
the disclosed EOS primitive. PR Henry values agree to scaled differences
below 3.6e−61; this is arithmetic agreement within the same model.

Another 126 independent finite-dilution states approach the trace limit through
solute fractions 1e−5, 1e−7, 1e−9. All registered refinement gates pass; the largest
finest-step log error is 1.29e−8. Exact inactive-pair checks confirm that H2-O2
interactions do not alter either trace-in-water limit and that changing one
gas-water pair leaves the other gas limit unchanged. Pure-water roots remain
identical across cards.

[Four exact replays](henry-comparison-replay.json) on existing Python 3.12/3.11
preserve 18 frozen source/first-output files. [Six forged studies](henry-comparison-forgeries.json)
are denied, covering false validation, wrong log units, forged errors/screens,
missing roots/cases and mismatched pressure. Nine development tests pass on
each runtime. [Native verification](henry-comparison-native-checks.json) passes
25 legacy tests, 824 replayed attempts, 816 independent pack ledgers and 31 legacy
FND envelopes. [One new FND envelope](henry-comparison-fnd.json) passes integrity
checks and three tamper denials; this does not certify physical accuracy.
The [owner receipt](henry-comparison-verification.json) binds these boundaries.

## Consequences and limits

The inherited PR model now has a quantified disagreement against an external
empirical correlation. The older 21 phase candidates remain numerical results
of that model; this comparison supplies no validation of their finite phase
fractions or compositions. No earlier first result or failed audit is changed.
The new pressure domain extends only this kernel to 12.5 MPa at 500–600 K.

At the imposed IAPWS pressure, PR's dense-minus-dilute pure-water ln-fugacity
offsets are 0.00798, 0.01087 and 0.00774. Thus its solvent branches are not exactly
at their own coexistence condition. We retain that discrepancy and export no
equilibrium distribution constant from the forced branch ratio. The reference
is not moved to arbitrary 3/5 MPa conditions, nor to finite concentrations.

The source's reported ln-fit RMS is a descriptive fit scale, not a pointwise
confidence interval; the authored 20% screen is not measurement uncertainty or
an intended-use acceptance criterion. No raw measurement holdout or calibration
is performed. A defensible next step needs rights-cleared mixture/solubility
observations and an independently held-out comparison before selecting a
revised mixing model. Reactive phase equilibrium, kinetics and operating/device
qualification remain open. Source export and fresh installation stay
storage-gated; only bounded task-owned temporary render files were removed.
