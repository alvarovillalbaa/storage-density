# Relaxed profiles raise both remaining coexistence lower bounds

The new rational profiles raise the lower coexistence bounds for the
two remaining complementary pairs. At interaction 3 and mean 0.15,
the periodic lower bound rises from **0.009627785202** to
**0.009863129283**. At interaction 4 and the same mean, the free-endpoint
lower bound rises from **0.487464199487** to **0.490814636596**.
The results also hold for the complementary mean 0.85.

| Interaction | Boundary | Grid stiffness | Previous lower | Refined lower | Retained upper |
|---:|---|---:|---:|---:|---:|
| 3 | Periodic | 0.01 | 0.009627785202 | 0.009863129283 | 0.014450806509 |
| 4 | Free endpoints | 0.5 | 0.487464199487 | 0.490814636596 | 0.958268996410 |

Both grid stiffnesses remain inside their brackets. For the selected
fields, the energy excess at the respective grid stiffness is about
**+0.000119285** and **+0.000219663** in dimensionless units. Those
positive excesses apply to these profiles. An overall uniform minimum
at either target still requires a certificate covering every
admissible profile. The grid retains two open cases per boundary.

The search relaxes nodal compositions on a piecewise affine profile
while preserving the mean. It starts from the inherited profile and
four declared ramps for each interaction. The best rational witness
in each pair comes from the inherited starting profile on the finer
mesh. The proof restores exact inventory after rounding and integrates
the bulk and gradient terms with directed intervals. Reflecting the
compressed half-profile to obtain the periodic field keeps the bulk
integral and multiplies the squared-derivative integral by four.
[Method and protocol](../../../../successors/relaxed-composition-witness-v1/README.md)

The separate audit verified ten candidate fields, their ten direct
complements, and twenty periodic fields and complements. It integrated
the energy with independent logarithm and π intervals, rounding the
logarithm intervals outward before summation. The result replayed
byte for byte in a Gitless offline stage. The initial unrounded audit
reached its 900-second runtime limit. The bounded audit completed on
the same captured profiles. The native EN-02
checks passed 25 unit tests, 824 frozen replay cases and 31 FND-01
envelopes. The bounds apply to static dimensionless free energy at fixed
inventory. Material calibration and kinetics require independent evidence.
[Exact outcome](../../../../successors/relaxed-composition-witness-v1/results/study.json) ·
[Bounded audit method](../../../../successors/relaxed-witness-bounded-audit-v1/README.md) ·
[Verification](relaxed-composition-witness-verification.json) ·
[Preceding grid](optimized-composition-offset-findings.md)
