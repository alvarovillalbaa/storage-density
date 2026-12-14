# Full composition span tightens coexistence thresholds

Accounting for the excursion from minimum to maximum composition
tightens the upper coexistence bounds for all ten complementary pairs
in the one-dimensional regular-solution study. The reductions range
from **1.87% to 35.11%**. The previous explicit lower-energy profiles
remain valid. Four more grid cases have a unique uniform minimum with
free endpoints, and two more do so with periodic boundaries.

The largest reduction is at interaction 4 and mean composition 0.15
or 0.85. The free-endpoint upper bound drops from **1.476699358** to
**0.958268996**. Better quadrature alone lowers it to **1.460723880**,
so most of the reduction comes from including the minimum in the
transition integral. The limiting certificate for mean 0.15 is the
minimum interval [33/320, 9/80] and maximum interval [55/256, 7/32].

## Threshold changes

Each row applies at the given mean and its complement. Values are
dimensionless and rounded for display. The frozen outcome preserves
the exact rational proof thresholds.

| Interaction | Lower mean | Retained free lower | Previous free upper | Updated quadrature only | Full span free upper |
|---:|---:|---:|---:|---:|---:|
| 2.01 | 0.45 | 0.000156522 | 0.000812712 | 0.000760087 | 0.000760087 |
| 3 | 0.10 | 0.001219563 | 0.001946336 | 0.001929464 | 0.001909917 |
| 3 | 0.15 | 0.038511141 | 0.062367962 | 0.061964024 | 0.057803226 |
| 3 | 0.20 | 0.190577812 | 0.681358048 | 0.674608985 | 0.452304839 |
| 4 | 0.05 | 0.003827464 | 0.004564035 | 0.004517812 | 0.004478676 |
| 4 | 0.10 | 0.095439759 | 0.116324877 | 0.115522758 | 0.108848371 |
| 4 | 0.15 | 0.487464199 | 1.476699358 | 1.460723880 | 0.958268996 |
| 6 | 0.01 | 0.000376185 | 0.000418089 | 0.000402224 | 0.000401847 |
| 6 | 0.05 | 0.093861936 | 0.105406434 | 0.104200843 | 0.100881660 |
| 6 | 0.10 | 1.084158330 | 2.996897302 | 2.891951080 | 2.271055093 |

Subdividing the minimum range tightens nine of the ten bounds beyond
the quadrature control. All six newly certified grid cases require
that subdivision. In the exact periodic transfer, both endpoints
of each stiffness bracket are the corresponding free-endpoint
values divided by four.

| Grid verdict | Free endpoints | Periodic boundaries |
|---|---:|---:|
| Uniform is the unique global minimum | 1,154 | 1,255 |
| A competing profile has lower energy | 308 | 207 |
| Unresolved inside the bracket | 8 | 8 |

## Calculation and verification

The potential can be shifted and tilted without changing the comparison
at fixed inventory once the constant shift is accounted for. The
gradient–potential inequality charges the full composition interval
that every field in a given pair of extrema bins must cross. Integrating
the chord between directed square-root bounds improves the enclosure
on each composition cell. The upper certificate covers all admissible
one-dimensional profiles in each bin. [Continuum derivation](../../../../successors/complete-composition-path-v1/README.md) ·
[Square-gradient free energy](https://doi.org/10.1063/1.1744102)

The independent audit checked **38,709** bin certificates, 147 threshold
views, and 1,470 grid states per boundary. It used a separate logarithm
enclosure, with byte-identical replay in a Gitless, offline stage.
The native EN-02 checks also verified 25 unit tests, 824 frozen replay
cases and 31 FND-01 envelopes. The conclusion concerns static energy at
fixed inventory. Material-specific coefficients, nucleation dynamics and
cell performance require independent evidence.
[Exact outcome](../../../../successors/complete-composition-path-v1/results/study.json) ·
[Verification](complete-composition-path-verification.json) ·
[Predecessor](composition-path-findings.md)
