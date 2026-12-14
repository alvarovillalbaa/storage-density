# Stationary profiles and global-minimum exclusions at half mean

Last updated: 2026-11-19

The [frozen successor](../../../../successors/stationary-branch-v1/README.md)
constructs **19 symmetric stationary fundamentals** in the same dimensionless
closed gradient functional as finite-gradient-v1. Of 42 authored amplitude
cards, 23 have no finite-period monotone zero-mu orbit of that amplitude.
Three reflection/replication slots per card retain all 126 slots: 57 stationary
views and 69 explicit no-orbit slots. A stretched single-transition competitor
excludes **38 replicated views** (n=2 or 3) from global minimality. Global
minimality of all 19 fundamentals remains **NOT_DETERMINED**.

## Complete denominators and provenance

| Interaction w | Amplitude cards | Stationary fundamentals | No orbit in this family | Stationary replication views |
|---|---:|---:|---:|---:|
| 0 | 6 | 0 | 6 | 0 |
| 1 | 6 | 0 | 6 | 0 |
| 2 | 6 | 0 | 6 | 0 |
| 201/100 | 6 | 2 | 4 | 6 |
| 3 | 6 | 5 | 1 | 15 |
| 4 | 6 | 6 | 0 | 18 |
| 6 | 6 | 6 | 0 | 18 |
| Total | 42 | 19 | 23 | 57 |

The seven interactions and four smallest amplitudes are reused, already exposed
parent cards. Amplitudes 3/8 and 7/16 and replication counts 1,2,3 are authored
extensions. All mean compositions are 1/2. Here amplitude determines b; these
are not solutions evaluated on the parent's original ten-value b grid, new
measurements or an independent empirical holdout. The
[source binding](../../../../successors/stationary-branch-v1/source-binding.json)
pins earlier model, source and first outcomes. No earlier study is edited.

## What stationarity and energy establish

The [derivation](../../../../successors/stationary-branch-v1/reference.md)
uses the first integral of the Euler equation and a monotone quarter-period
quadrature. D_delta(1)=w-atanh(2delta)/delta must be positive. This strict
condition decides all selected cards; it refuses only this symmetric monotone
family. Neumann endpoints, constant chemical potential mu=0 and mean1/2 follow
from the whole implicit construction. Five right-half knots per fundamental
are reported as enclosed quadrature coordinates, with reflection supplying the
other half; they are not finite-difference residuals or dynamics.

The branch derivative proves all 19 fundamentals have lower energy than uniform
composition. Direct numerical bounds resolve 13 as negative and leave 6
**INDETERMINATE**: delta 1/256 and 1/64 at each of w=3,4,6. The theorem and numeric
sign are separate fields. These six intervals remain in the raw reports and
tables; the analytical result does not alter or narrow their numerical bounds.

Representative outward displays (all quantities dimensionless):

| w | delta | b interval | Energy minus uniform interval | Numerical sign |
|---|---|---|---|---|
| 201/100 | 1/256 | [0.019938945260, 0.019938965131] | [-0.000000000190813850, -0.000000000042105437] | NEGATIVE |
| 201/100 | 1/64 | [0.019020708997, 0.019021027145] | [-0.000000031145486996, -0.000000028839063784] | NEGATIVE |
| 3 | 1/4 | [1.710379005980, 1.710481090105] | [-0.002426411729753227, -0.002371036119719955] | NEGATIVE |
| 4 | 1/4 | [3.711664848853, 3.711766767776] | [-0.002430127665026306, -0.002313700929199616] | NEGATIVE |
| 6 | 1/4 | [7.712234229690, 7.712336079950] | [-0.002479346505298393, -0.002240842235993781] | NEGATIVE |

For replication n, b_n=b_1/n² and energy equals the fundamental's at b_1.
At that same b_n the stretched single-transition competitor reduces gradient
energy by (1-1/n²)G, with G>0. It has identical potential distribution and mean.
This strict constructive comparison excludes all 38 n>=2 views from global
minimality. It proves neither local instability nor convergence to another
stationary profile. For n=1 the competitor is identical and gives no global
minimum certificate. A stationary solution alone is therefore insufficient
to identify finite-domain equilibrium in this model.

## Checks and retained failures

The [freeze](../../../../successors/stationary-branch-v1/freeze.json) precedes
the first complete matrix, but is local registration rather than external
preregistration. Primary Decimal60 directed series arithmetic encloses period,
gradient and energy using 2,048 monotone Darboux intervals. An independent
Decimal100 logarithmic-potential implementation with a different pi identity
and 4,096 intervals checks 285 nested intervals. It shares the written model,
monotonicity argument and Decimal backend. Its point pads are numerical
consistency allowances; the primary enclosure carries the numerical
certificate. Neither implementation is a formal proof checker.

All 18 T2 development controls pass per runtime, followed by four exact
study/audit phase replays across Python3.11/3.12. All 25 native EN02 tests pass
per runtime. Twelve complete-report corruptions are refused with structured
errors. Five FND artifact envelopes and 15 hash/producer/unit tamper refusals
pass. The [first FND runtime failure](stationary-branch-contract-runtime-failure.json)
is preserved: base Python3.11 lacks jsonschema; the existing Python3.12
environment completes FND checks without installation. Scientific code and
first outcomes did not change after freeze.

The [analysis](stationary-branch-analysis.json) binds complete
[42-card](stationary-branch-cards.csv), [126-slot](stationary-branch-replications.csv)
and [95-knot](stationary-branch-knots.csv) tables. These retain raw exact dyadic
bounds and outward decimal displays. The [owner verification](stationary-branch-verification.json)
and [workspace verification](../../../../../docs/results/2026/11-19/stationary-branch-verification.json)
record runtime checks, full readbacks, preservation and storage limits.

## Applicability and next question

[Burch and Bazant 2009, equations 1,2,5–7 and closed-CH discussion](https://arxiv.org/html/0906.3869v1)
were inspected for model/boundary context. Surface reactions and the paper's
physical parameters are excluded. No physical chemistry improvement,
particle size, temperature, mobility, time, electrode OCV, pack energy or
measured validation follows. No full finite-domain miscibility map,
fundamental global-minimum proof or nonlinear stability classification is
claimed. Those questions need a separately scoped successor and proof.
The most direct next step is a global characterization at mean 1/2, followed
by a justified extension beyond that symmetry; physical applicability still
requires independent coefficients and measurements. Export/fresh installation
remain storage-gated. No hardware, publication, operating authority or
recovered-laptop reconciliation was performed. The portfolio goal stays active.
