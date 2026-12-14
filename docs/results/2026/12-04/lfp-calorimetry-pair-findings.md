# Differential enthalpy separates the fitted LiₓFePO₄ laws

At 300 °C, the nominal pair **x = 0.225 and 0.4175** separates the sixth-degree law from all three frozen quintics by at least **13.317 J/mol** with exact compositions. A common additive offset cancels when subtracting the two enthalpy readings. With an independent composition error of ±0.001, the same pair retains **7.058 J/mol** of guaranteed separation. [Fitted thermodynamic laws](../12-03/lfp-entropy-degree-six-findings.md) · [Retuned quintic controls](../12-03/lfp-entropy-quintic-margin-findings.md)

| Independent Li fraction halfwidth | Best possible minimum separation (J/mol) | Supremum of independent error per enthalpy read (J/mol) |
| ---: | ---: | ---: |
| 0 | 13.317–13.607 | 3.329–3.402 |
| 0.001 | 7.058–7.329 | 1.764–1.833 |
| 0.005 | 0–0.014 | 0–0.0035 |

The table gives outward-rounded bounds over every nominal pair in 0.225–0.435 with at least 0.04 separation in lithium fraction. The minimum compares the sixth-degree law against its closest quintic at that pair. Each independent heat-read error enlarges the differential range twice, and both competing ranges must stay disjoint. This makes the per-read budget one-quarter of the separation, with a strict inequality at a touching boundary. Composition uncertainty is allowed independently for each sample and under each tested law. [Method](../../../../successors/lfp-calorimetry-pair-v1/README.md)

With **±1 J/mol** of independent error on each enthalpy read, the pair still distinguishes the laws at a composition halfwidth of **0.00145**. Its guaranteed separation is 4.2438 J/mol, above the 4 J/mol requirement. At **0.00150**, no admissible pair can meet the requirement. The global upper bound is 3.9770 J/mol there. These are adjacent points on the registered 0.00005 composition grid. The nine tested radii and their exact continuum covers are retained. [Frozen result](../../../../successors/lfp-calorimetry-pair-v1/results/study.json)

At exact compositions, the witness predicts a differential of about **−12.96 J/mol** for the sixth-degree fit. The matched degree-five control gives **+0.36 to +0.38 J/mol** and the two retuned fits give just over **+20 J/mol**. The matched degree-five law sets the closest alternative. The fixed comparison pair x = 0.23 and 0.33 gives only 8.63 J/mol at exact compositions and 4.17 J/mol at ±0.001.

The calculation compares isothermal enthalpy differences between a homogeneous state and the equilibrium phase mixture. Dodd's published calorimetry used x = 0.47 in a scanning experiment through the lower-temperature transition. That trace supplies no reading of this pair. Sample preparation, reaction kinetics, temperature error, calorimeter gain and sample-dependent offsets remain unverified. [Dodd dissertation, Chapter 4](https://thesis.library.caltech.edu/1662/1/JoannaDodd_thesis.pdf#page=64)

The audit independently verifies all eight endpoints of the refined tangent brackets, reconstructs the heat polynomials and checks the rectangle covers. Python 3.11 reproduces the captured bytes and Python 3.12 validates the mathematical certificates in a network-denied Gitless export. The native pack replay and FND-01 schema checks use their compatible existing interpreters. [Verification](lfp-calorimetry-pair-verification.json)
