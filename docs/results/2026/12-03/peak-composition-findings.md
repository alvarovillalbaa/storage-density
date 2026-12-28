# Composition limits tighten phase-separation thresholds

Bounding the largest composition a lower-energy profile can reach
certifies **44 previously unresolved cases** as uniquely uniform.
There are **26** new certificates with free endpoints and **18**
with periodic boundaries. At interaction 6 and mean composition
0.01 or 0.99, the certified free-endpoint upper stiffness falls
from **1.323726724** to **0.006466796**, a factor of about **205**.
The periodic upper bound is **0.001616699**. These bounds identify
stiffnesses at which uniform is the unique global minimum.
[Exact threshold and grid records](../../../../successors/peak-composition-v1/results/study.json)

| Interaction | Lower mean | Previous free upper | Refined free upper | Refined periodic upper |
|---:|---:|---:|---:|---:|
| 3 | 0.10 | 0.261314480 | 0.134381334 | 0.033595334 |
| 4 | 0.05 | 0.753563154 | 0.100655864 | 0.025163966 |
| 4 | 0.10 | 1.460538132 | 1.071317161 | 0.267829290 |
| 4 | 0.15 | 2.104848239 | 2.077695563 | 0.519423891 |
| 6 | 0.01 | 1.323726724 | 0.006466796 | 0.001616699 |
| 6 | 0.05 | 3.104594847 | 0.927191327 | 0.231797832 |
| 6 | 0.10 | 4.599275829 | 3.991735547 | 0.997933887 |

Displayed values are rounded. Each row applies to the complementary
mean. Seven of the ten interval-valued pairs have strictly tighter
upper endpoints. At interaction 6 and mean 0.01, the free coexistence
bracket still spans approximately 0.000376185 to 0.006466796.

| Grid verdict | Free endpoints | Periodic boundary |
|---|---:|---:|
| Uniform is the unique global minimum | 1,118 | 1,237 |
| An admissible profile has lower energy | 308 | 207 |
| Unresolved inside the bracket | 44 | 26 |

The proof combines fixed inventory, the peak and trough of a profile,
and its minimum required gradient energy. Each valid composition cut
strengthens the entropy bound for all remaining energy competitors.
The separate audit verified 138 cuts, seven terminal energy proofs,
147 threshold views and 1,470 grid roles for each boundary condition.
The replay and audit used existing Python 3.11 and 3.12 runtimes in a
Gitless stage with networking denied.
[Continuum derivation](../../../../successors/peak-composition-v1/README.md) ·
[Verification](peak-composition-verification.json)

The bounds concern static dimensionless energy. Actual material
coefficients, transition kinetics and device performance require
separate evidence.
