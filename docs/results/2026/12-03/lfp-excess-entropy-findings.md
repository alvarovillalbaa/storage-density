# Cubic excess entropy fits the closure temperatures and misses the dome shape

A cubic correction to the excess entropy brings both frozen LiₓFePO₄
models to the drawn closure temperatures, about 315 and 281 °C. Both
models put the Li-poor closure at a lower lithium fraction than the
0.30–0.37 interval read from Figure 6. The mismatch cannot be removed by
choosing different coefficients within this cubic correction family while
keeping either 260 °C fit and both drawn temperature bands.
[Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

| Frozen 260 °C branch | Li-poor closure, °C | Li-poor Li fraction | Li-rich closure, °C | Li-rich Li fraction |
| --- | ---: | ---: | ---: | ---: |
| Figure 6 reading bands | 310–320 | 0.30–0.37 | 276–286 | 0.71–0.79 |
| Quartic reference, cubic correction | 315.00186–315.00188 | 0.25133–0.25134 | 281.00079–281.00089 | 0.74778–0.74779 |
| Quintic reference, cubic correction | 315.00113–315.00114 | 0.28207–0.28208 | 281.00071–281.00072 | 0.77014–0.77015 |

Temperature entered coefficient selection. The two apex compositions were
read independently of that calculation from the drawn arcs of the same
figure. The table rounds the model enclosures outward. Both corrections
keep the 260 °C free energy intact and give strictly positive increments
in curvature on warming throughout the composition domain. A quadratic
correction, which adds constant excess-entropy curvature, fails even the
two temperature bands for both branches.
[Construction and exact results](../../../../successors/lfp-excess-entropy-v1/results/study.json)

At a prescribed Li-poor critical temperature and composition, zero
curvature and zero curvature derivative fix both correction coefficients.
Across all 64 composition cells and both temperature endpoints, those
coefficients leave negative curvature at a fixed Li-rich composition at
286 °C. This is inconsistent with closure by 286 °C. After division by
the 533.15 K reference temperature, the upper bounds on the normalized
curvature numerator are −0.09047 for the quartic reference and −0.03112
for the quintic reference, rounded upward. The proof covers
every intervening Li-poor temperature because the tested margin is affine
in reciprocal temperature rise.
[Continuous exclusion method](../../../../successors/lfp-excess-entropy-shape-v1/README.md) · [Exact certificate](../../../../successors/lfp-excess-entropy-shape-v1/results/study.json)

Both studies replayed byte for byte in read-only, network-denied Gitless
exports. The independent audit checked every candidate extremum and 256
composition-cell and temperature-endpoint combinations. Native checks
reproduced 824 scenarios and validated all 31 stored FND-01 envelopes.
The reference is one proposed phase diagram with graphical reading
intervals. The conclusion applies to the two retained free energies and
the tested entropy family. A higher-order correction and transfer to
independent measurements remain unresolved.
[Construction verification](lfp-excess-entropy-verification.json) · [Shape verification](lfp-excess-entropy-shape-verification.json)
