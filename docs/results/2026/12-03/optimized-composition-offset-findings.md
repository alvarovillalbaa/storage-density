# Refined transition bounds resolve twelve coexistence cases

The regular-solution grid now has **twelve more certified uniform
minima**, six with free endpoints and six with periodic boundaries.
Four of the six distinct free-equivalent stiffness tests pass. Across
the whole 1,470-state grid per boundary, 1,160 free-endpoint and 1,261
periodic states have a unique uniform minimum. Two cases per boundary
remain open.

| Interaction | Means | Previous free upper | Refined free upper | Refined periodic upper |
|---:|---|---:|---:|---:|
| 3 | 0.20, 0.80 | 0.452304839 | 0.25 | 0.0625 |
| 6 | 0.10, 0.90 | 2.271055093 | 1.6 | 0.4 |

The free-endpoint upper bounds for those pairs fall by **44.73%** and
**29.55%**. The previously certified lower-energy fields put their
free lower bounds at about 0.190578 and 1.084158, respectively. All
other threshold bounds carry forward from the full-span study.
The periodic bounds use the exact factor of four in the
one-dimensional functional.

The calculation represents a composition excursion by intervals for its
minimum and maximum. It computes the integral of the square root of the
affine lower potential with an exact formula and directed rounding,
tries a finer set of tilts,
and optionally raises the potential shift while preserving its nonnegative
enclosure. Difficult boxes are bisected. Every box must have a positive
energy certificate to classify a target as uniform. The successful test
at interaction 6 and free stiffness 1.6 uses one certified leaf with the
increased offset. The study treats the refinements as one procedure.
[Derivation and protocol](../../../../successors/optimized-composition-offset-v1/README.md)

The four remaining open grid cases are the two means 0.15 and 0.85 at
interaction 3 and periodic stiffness 0.01, and the same two means at
interaction 4 and free stiffness 0.5. The searches reached the split
limit at one box in each canonical case. After the first unresolved box,
170 and 608 boxes, respectively, were unattempted. The two retained
brackets are about [0.009628, 0.014451] for the periodic case and
[0.487464, 0.958269] for the free case.

The independent audit verified all six target attempts, including
1,046 strict leaf certificates and both unresolved leaves. The result
replayed byte for byte in a Gitless offline stage. The native EN-02
checks passed 25 unit tests, 824 frozen replay cases and 31 FND-01
envelopes. The bounds apply to static dimensionless free energy at fixed
inventory. Material calibration and kinetics require independent evidence.
[Exact outcome](../../../../successors/optimized-composition-offset-v1/results/study.json) ·
[Verification](optimized-composition-offset-verification.json) ·
[Previous bounds](complete-composition-path-findings.md)
