# All coexistence grid cases classified

The four remaining cases have a **unique uniform minimum** of the
one-dimensional regular-solution energy. The certificate covers every
admissible composition profile with the specified mean. This closes
the classification of all 1,470 grid states for each boundary condition.

| Interaction | Means | Boundary | Final lower bound | Final upper bound |
|---:|---|---|---:|---:|
| 3 | 0.15, 0.85 | Periodic | 0.009863129283 | **0.01** |
| 4 | 0.15, 0.85 | Free endpoints | 0.490814636596 | **0.5** |

The lower bounds are from the preceding explicit profiles. The upper
bounds are the tested stiffnesses, at which the energy excess is
strictly positive for every nonuniform field. The continuous
coexistence thresholds are still bracketed. For interaction 3 the
periodic bracket width is about 0.000136871. For interaction 4 the
free-endpoint width is about 0.009185363. [Preceding lower bounds](relaxed-composition-witness-findings.md)

## Complete grid census

| Verdict | Free endpoints | Periodic boundaries |
|---|---:|---:|
| Uniform is the unique global minimum | 1,162 | 1,263 |
| A nonuniform profile has lower energy | 308 | 207 |
| Total classified | 1,470 | 1,470 |

The study retains the earlier composition-range certificates and
adds proofs for the 780 remaining minimum–maximum boxes. The tighter
spectral inequality proves 34 boxes. The other 746 have positive
transition energy using optimized potential tilts and offsets,
evaluated with rational lower chords and directed integration. Both
target covers close at the registered stiffness without further
subdivision. [Method](../../../../successors/continuous-composition-dual-v1/README.md)

The independent audit reconstructs the complete covers and all grid
verdicts. The frozen result replayed byte for byte in a Gitless
offline stage. The native EN-02 checks passed 25 unit tests, 824
frozen replay cases and 31 FND-01 envelopes. The grid classification
is a static dimensionless result at fixed inventory. Material
calibration, kinetics and storage-device performance require
independent evidence.
[Exact outcome](../../../../successors/continuous-composition-dual-v1/results/study.json) ·
[Verification](continuous-composition-dual-verification.json)
