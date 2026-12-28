# Published oxygen means retain large nominal PR differences

The [oxygen-observation successor](../../../../successors/oxygen-observation-v1/README.md)
adds the complete26-row pure-water block of published experimental means from
[Cramer1982,RI8706](../../../../successors/oxygen-observation-v1/sources/Cramer1982-RI8706.pdf).
These are source-reduced means,not raw replicate measurements. Two rows lie
inside the existing500..600K Henry kernel;the other24 are retained as domain
exclusions. No parameter is fitted and no validation gate is opened.

The raw report matches the official CDC SHA512. The [source audit](../../../../successors/oxygen-observation-v1/source-audit.json)
records visual inspection of the Water block,units,methods and error table.
The [26-row admission table](oxygen-observation-admission.csv) retains nominal
Celsius,total reactor pressure and modified Henry mean,plus exact SI conversions.
It distinguishes this experimental content from the unavailable individual
measurements and row-level repeat counts. Brine columns and smoothed tables
are excluded rather than mixed into the pure-water comparison.

## Nominal pressure diagnostics

The zero-interaction card gives the following conditional comparison:

| Nominal T,K | Total P,MPa | Reported mean,GPa | PR liquid limit,GPa | Nominal difference | PR pressure effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| 513.85 | 6.7 | 2.940 | 1.172484 | -60.120% | +4.320% |
| 561.15 | 12.3 | 1.350 | 0.663186 | -50.875% | +9.252% |

The last column compares the model at reported total pressure with the same
model at IAPWS water-saturation pressure and the same nominal temperature.
Those saturation pressures are3.388334 and7.227353MPa. Pressure matching
raises the model liquid trace reference,while the large nominal differences
remain. It does not redo the experiment's reduction or establish the physical
model error.

The [14-row comparison table](oxygen-observation-comparisons.csv) preserves all
seven inherited interaction cards. Every nominal comparison remains outside
the authored descriptive20% screen. Inactive-pair cards duplicate oxygen
predictions:there are six distinct model values across two experimental means,
not14 independent observations. The screen remains a descriptive convention,
not measurement uncertainty or an intended-use accuracy criterion.

Four source-instrument scenarios per comparison use temperature changes of
plus/minus2K and total-pressure changes of plus/minus0.068MPa. For the zero
card,the calculated corner values span1.140599..1.205174GPa and
0.643379..0.683380GPa. These are four evaluations per anchor,not extrema
certificates over a continuous region or confidence bounds. Print rounding,
other experimental errors and unknown correlations remain outside those sets.
The source's5.8% experimental-error estimate is recorded without turning it
into a pointwise interval.

## Why these means do not yet validate the mixture model

The source estimated vapor composition and used a generalized-chart pure-gas
fugacity coefficient under an ideal vapor-solution assumption. Our model
quantity is the liquid infinite-dilution fugacity coefficient at reported
nominalT,totalP. Source vapor composition,original reduction inputs and finite
concentration are not reconstructed,so the two quantities retain a processing
mismatch. The [derivation and source boundary](../../../../successors/oxygen-observation-v1/reference.md)
make this distinction explicit.

The newly accessible [NIST-hosted2003 paper](../../../../successors/oxygen-observation-v1/sources/Harvey2003.pdf)
identifies this report as a source of the IAPWS oxygen fit:15 points considered
and13 accepted. Exact membership of the26 reported rows is unresolved. The
paper also describes temperature-scale conversion. This stage uses only
nominal C+273.15 conversion and supplies no ITS-90 correction. No row from
this exposed source family is designated an independent reference holdout.
The older failed article-access record remains unchanged;this is new access.

## Verification and retained limitations

The [first independent audit](../../../../successors/oxygen-observation-v1/results/independent.json)
passes1,411 checks over all84 primary pressure states,using physical-volume
root isolation and extensive residual Helmholtz derivatives. Maximum scaled
primary/reference differences are below4.8e−61. Six finite-dilution controls
at the two zero-card source anchors approach the liquid trace limit. This is
implementation evidence within the inherited EOS,not empirical qualification.

[Exact raw readback](oxygen-observation-exact-readback.json) passes175 rational
source-unit and decimal-serialization consistency checks. [Four exact replays](oxygen-observation-replay.json)
on Python3.12/3.11 preserve all19 frozen stage files. Ten distinct-fixture
development tests pass per runtime. [Native verification](oxygen-observation-native-checks.json)
passes25 legacy tests,824 replayed attempts,816 independent ledgers and31
legacy FND envelopes. [One new envelope](oxygen-observation-fnd.json) passes
integrity and three tamper checks;FND supplies no mechanics/chemistry validation.

[Seven source/scientific forgeries](oxygen-observation-forgeries.json) are
refused. Missing cases or roots can terminate the frozen auditor with a
refusal exception instead of structured FAIL. The [first harness failure](oxygen-observation-forgery-harness-first-failure.json)
preserves its original source and expectation;the corrected runner records
those exceptions as denials while still requiring pristine PASS. No frozen
audit code or first study output is edited. Structured malformed-report
diagnostics remain a software limitation.

The [owner receipt](oxygen-observation-verification.json) binds this local work.
The earlier41/42 Henry disagreements,phase results,seed failures and denied
measured-cell validation remain unchanged. Raw replicates,source reduction
inputs,traceable temperature scale and a separate validation family remain
necessary. No fitted mixing model,finite-phase validation,storage-energy
advantage,hardware or operating claim follows. Source export and fresh
installation remain storage-gated.
