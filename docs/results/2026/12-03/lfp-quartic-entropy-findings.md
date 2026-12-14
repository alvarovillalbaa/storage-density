# Quartic excess entropy fits the LiₓFePO₄ apexes and misses one 300 °C contact

A quartic excess-entropy correction to the frozen **quintic** 260 °C
free energy puts both dome closures inside their graphical temperature
and composition bands. The same candidate misses the higher-composition
contact of the Li-poor gap at 300 °C by at least **0.02463 in Li fraction**.
That isotherm was held out from coefficient selection.
[Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

| Quantity | Certified model enclosure | Figure 6 reading band |
| --- | ---: | ---: |
| Li-poor closure temperature, °C | 314.99999–315.00004 | 310–320 |
| Li-poor closure composition | 0.3099999–0.3100001 | 0.30–0.37 |
| Li-rich closure temperature, °C | 281.00000–281.00004 | 276–286 |
| Li-rich closure composition | 0.7628273–0.7628276 | 0.71–0.79 |
| Lower contact at 300 °C | 0.20235–0.20435 | 0.18–0.22 |
| Higher contact at 300 °C | 0.42605–0.43037 | 0.455–0.50 |

For the frozen **quartic** 260 °C free energy, the entire quartic
correction family with positive warming curvature fails the two
temperature bands and the Li-poor composition band. For the quintic
reference, the same family excludes the Li-poor closure interval
0.34–0.37. The proof combines the two critical-point conditions at
the Li-poor closure with the necessary survival of the Li-rich gap
through 276 °C. These conditions bound the normalized warming
numerator at `x=0.53` from above by −0.11560 and −0.10247 respectively.
The exclusion covers the intervals between mesh boundaries.
[Method and applicability conditions](../../../../successors/lfp-quartic-entropy-v1/README.md)

An exact interval cover at 300 °C establishes two changes of sign in
curvature, with strictly convex outer branches. The ordering of the
two outer minima reverses between the two tested tilts. This encloses
the common supporting tangent and both binodal contacts. The independent
audit recomputed the tilt comparisons with Decimal logarithms and
checked 65,536 composition-cell and temperature-endpoint combinations
for the family bounds. Replay was byte-identical in a network-denied,
read-only Gitless export. Native checks reproduced 824 scenarios and
validated 31 stored FND-01 envelopes.
[Exact outcome](../../../../successors/lfp-quartic-entropy-v1/results/study.json) · [Verification](lfp-quartic-entropy-verification.json)

The reading bands describe graphical precision in the authors' proposed
diagram. The 300 °C discrepancy applies to the constructed candidate.
Other admissible coefficients near the lower end of the Li-poor band
and transfer to independent measurements remain open.
