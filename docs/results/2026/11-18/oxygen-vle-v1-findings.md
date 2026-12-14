# Finite oxygen/water coexistence changes the apparent reference modestly

The [binary oxygen/water successor](../../../../successors/oxygen-vle-v1/README.md)
now resolves finite liquid and vapor compositions at the two exposed source
conditions. Six candidates converge across the three authored O2/water
interaction values−0.05,0,+0.05. Hydrogen is exactly absent and no reaction is
imposed. No interaction is fitted to the published means.

The [earlier source intake](../11-17/oxygen-observation-v1-findings.md) compared
the pure-water liquid trace reference with reported reduced means. This stage
quantifies three additional effects within the inherited PR model. Its
source-like calculation substitutes PR pure-gas fugacity and IAPWS saturation
for the unavailable original chart/Keenan-Keyes inputs. It does not reproduce
the experiment's original reduction or establish physical model accuracy.

## Coexistence and the apparent reference

Both oxygen and water fugacities match between mechanically stable dense and
dilute roots. The zero-interaction cases give:

| Nominal T,K | Liquid O2 fraction | Vapor O2 fraction | Apparent reference,GPa | Nominal difference from published mean |
| --- | ---: | ---: | ---: | ---: |
| 513.85 | 0.002656885 | 0.427625468 | 1.256532 | -57.261% |
| 561.15 | 0.007074462 | 0.305873978 | 0.732565 | -45.736% |

The liquid oxygen fractions are finite and differ from the trace limit.
The model vapor compositions also differ from the source-like Dalton
estimate. Each candidate is a binary stationary coexistence result at imposed
T/P,not a globally certified equilibrium or reconstructed apparatus state.
The [six-row table](oxygen-vle-results.csv) retains all three interaction cards,
phase compositions,factors,iteration counts and finite common-plane diagnostics.

For a candidate liquid fraction x and vapor fraction y,define
`kapp=phiPure_PR*(P-Psat_IAPWS)/x` and `kinf=P*phiO2L(x=0)`.
Phase fugacity equality gives

`ln(kapp/kinf)=ln(phiL(x)/phiL(0))+ln(phiPure_PR/phiV(y))+ln(yDalton/y)`.

The [derivation and source scope](../../../../successors/oxygen-vle-v1/reference.md)
identify the three factors. Their central-card logarithms are:

| Logarithmic contribution | 513.85K | 561.15K |
| --- | ---: | ---: |
| Finite liquid concentration | -0.023708723 | -0.065536298 |
| Pure versus mixed-vapor fugacity | -0.051911756 | -0.133812344 |
| Dalton versus equilibrium vapor fraction | 0.144851334 | 0.298845570 |
| Total apparent/trace log ratio | 0.069230854 | 0.099496928 |

These logarithms add;the corresponding multiplicative changes do not add
as percentages. The net apparent value increases7.168% and10.462% relative
to the same-pressure liquid trace reference. The individual concentration
and mixed-vapor terms are negative,while the vapor-composition term is positive.
The earlier nominal differences−60.12%/−50.88% become−57.26%/−45.74% under
these explicit model substitutions. Large nominal differences remain;this is
not a calibrated correction or a measured model-error estimate.

## Independent numerical evidence

The [first audit](../../../../successors/oxygen-vle-v1/results/independent.json)
passes556 checks. Primary logit Newton uses closed cubic-root fugacities and
converges in7 or8 iterations. The independent relaxed K-ratio method uses
physical-volume roots and derivatives of extensive residual Helmholtz energy;
it converges from a different seed in189..217 iterations. Endpoint composition
differences are below4.8e−51,and the apparent-reference differences are below
4.8e−55 on the recorded scaled metric. Neither solver uses the reported mean
as a fit target or initial guess.

There are132 registered composition probes and163 mechanically stable roots
across the six candidates. All sampled common-plane values are positive;
the smallest is4.03e−9 in G/RT units. This finite screen finds no lower plane
at those probes.It does not rule out an unprobed lower-G composition or phase.
Global equilibrium remains explicitly uncertified.

Each candidate also has a constructed one-mole midpoint parcel with half a
mole of each phase. [Exact readback](oxygen-vle-exact-readback.json) passes133
rational composition/species and decimal-consistency predicates. It verifies
selected-root duplication and the saved factorization residual. The constructed
parcel is algebraic evidence,not observed bulk composition or phase amounts.

[Four exact replays](oxygen-vle-replay.json) on existing Python3.12/3.11 preserve
all15 frozen stage files. [Seven forged studies](oxygen-vle-forgeries.json)
are rejected,with the independent nonlinear solves rerun. Ten analytic
development tests pass on each runtime. [Native verification](oxygen-vle-native-checks.json)
passes25 legacy tests,824 replayed attempts,816 independent pack ledgers and31
legacy FND envelopes. [One new envelope](oxygen-vle-fnd.json) passes raw
integrity and three tamper checks;FND does not validate thermodynamics.
The [owner receipt](oxygen-vle-verification.json) binds the local evidence.

## Remaining scientific boundary

The original vapor chart,water-pressure reduction,raw repeats and traceable
temperature scale remain unresolved. Source-family overlap with the IAPWS fit
is retained;there is no independent holdout. This stage changes only its own
binary pressure domain and adds no reactive,adiabatic,kinetic or installed
storage/device model. Previous observations,Henry disagreements,phase candidates
and failed audits remain unchanged. Global stability,experimental reduction
and independently calibrated mixture accuracy remain separate next steps.
Source export and fresh installation remain storage-gated.
