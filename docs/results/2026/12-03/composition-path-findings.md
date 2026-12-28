# Composition transition energy tightens phase-separation thresholds

Charging the gradient and potential energy needed to reach a higher
composition tightens the upper coexistence threshold for all ten
complementary pairs with interval-valued thresholds. Another **48 grid
cases** have a unique uniform minimum, with 32 at free endpoints and
16 on periodic intervals. At interaction 6 and mean composition 0.01
or 0.99, the free-endpoint upper stiffness falls from **0.006466796**
to **0.000418089**. The unchanged lower certificate rounds to
**0.000376185**.
[Frozen results](../../../../successors/composition-path-v1/results/study.json)

## Thresholds for the registered complementary pairs

Each row applies at the lower mean and at its complement. Values are
rounded for display. The exact records are authoritative at a boundary.

| Interaction | Lower mean | Inherited free lower | Previous free upper | Refined free upper | Refined periodic upper |
|---:|---:|---:|---:|---:|---:|
| 2.01 | 0.45 | 0.000156522 | 0.003580183 | 0.000812712 | 0.000203178 |
| 3 | 0.10 | 0.001219563 | 0.134381334 | 0.001946336 | 0.000486584 |
| 3 | 0.15 | 0.038511141 | 0.591037644 | 0.062367962 | 0.015591991 |
| 3 | 0.20 | 0.190577812 | 0.906747008 | 0.681358048 | 0.170339512 |
| 4 | 0.05 | 0.003827464 | 0.100655864 | 0.004564035 | 0.001141009 |
| 4 | 0.10 | 0.095439759 | 1.071317161 | 0.116324877 | 0.029081219 |
| 4 | 0.15 | 0.487464199 | 2.077695563 | 1.476699358 | 0.369174840 |
| 6 | 0.01 | 0.000376185 | 0.006466796 | 0.000418089 | 0.000104522 |
| 6 | 0.05 | 0.093861936 | 0.927191327 | 0.105406434 | 0.026351608 |
| 6 | 0.10 | 1.084158330 | 3.991735547 | 2.996897302 | 0.749224325 |

| Grid verdict | Free endpoints | Periodic interval |
|---|---:|---:|
| Uniform is the unique global minimum | 1,150 | 1,253 |
| An admissible profile has lower energy | 308 | 207 |
| Unresolved inside the bracket | 12 | 10 |

## Calculation and verification

An affine tilt of the bulk potential leaves energy differences at
fixed mean unchanged. After shifting the tilted potential uniformly
above zero, the gradient–potential inequality gives a lower bound
from every composition crossed on the way from the mean to the
peak. The strict energy test uses all spatial profiles whose peak is
in a given composition bin. Covering all bins excludes every
nonuniform competitor. At interaction 6 and mean 0.01, the controlling
bin runs from 15/16 to 241/256. The lower certificate comes from the
inherited explicit profile. [Continuum derivation](../../../../successors/composition-path-v1/README.md) ·
[Interface inequality context](https://archive.numdam.org/item/AIHPC_1987__4_5_487_0/)

A floating exploration that sampled the potential minimum on a uniform
lattice gave about 0.000271 for the free upper endpoint at interaction 6
and mean 0.01, below the existing lower witness. The sampled minimum
could miss a well between lattice points. The frozen calculation
encloses the potential over each complete cell and includes the
existing witness as a consistency check.

The independent implementation checked all **2,277 composition bins**,
including 1,653 affine-potential certificates, all 147 threshold views
and both 1,470-row grids. The byte-identical replay used Python 3.11.
The audit used Python 3.12. Both ran in a network-denied Gitless
stage. The native EN-02 verifier also passed all 25 unit tests, 824
replayed cases and 31 FND-01 envelopes.
[Verification](composition-path-verification.json)

The results address static dimensionless energy. Actual material
coefficients, nucleation dynamics and cell performance remain unverified.
