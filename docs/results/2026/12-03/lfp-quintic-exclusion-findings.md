# Degree five is excluded by the original LiₓFePO₄ reading bands

No excess-entropy correction of degree five or lower fits both
LiₓFePO₄ closure bands and both 300 °C contacts on either frozen 260 °C
reference while increasing curvature on warming at every composition.
The previously certified degree-six witness does fit. Six is therefore
the minimum correction degree within the temperature-linear model,
the two frozen reference laws and the original graphical bands.
[Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669) · [Degree-six witness](lfp-entropy-degree-six-findings.md)

The quintic 260 °C reference still excludes all upper contact positions
from **0.45485 to 0.50** with the original lower contact and closure bands.
The earlier retuned quintic law gives a certified upper contact of at
least **0.45477557** under the same conditions. Within this search range
the upper limit of admissible contacts is bracketed to less than 0.000075
in lithium fraction. The graphical band starts at 0.455. A closer
preliminary exclusion attempt at 0.45480 reached its 7,000-cell budget
with 945 apex cells unresolved.
[Retuned witness](lfp-entropy-quintic-margin-findings.md) · [Frozen method](../../../../successors/lfp-quintic-exclusion-v1/README.md)

| Frozen 260 °C reference | Upper contact band tested | Apex cells visited | Outcome |
| --- | ---: | ---: | --- |
| Quartic | 0.455–0.50 | 135 | Excluded |
| Quintic | 0.455–0.50 | 1,613 | Excluded |
| Quintic | 0.45485–0.50 | 3,089 | Excluded |

The computation covers the continuous rectangle of closure compositions.
In each cell, exact halfplane clipping bounds the temperature factors
allowed by the warming condition. Where some factors remain, a certified
positive tangent remainder excludes the entire lower contact band. Positive
curvature across the upper contact band extends that exclusion from its
lower edge through 0.50.

The certificate replayed byte for byte in a read-only, network-denied
Gitless export. The audit repeated the covers with independent
logarithm bounds and checked the Hermite quantities in power coordinates.
The native pack study reproduced 824 modeled scenarios and the 31
FND-01 envelopes passed separate checks.
[Exact outcome](../../../../successors/lfp-quintic-exclusion-v1/results/study.json) · [Verification](lfp-quintic-exclusion-verification.json)

The degree requirement applies to the reported reading bands and model.
The small contact margin leaves the physical phase boundary and the
calorimetric distinction between models open.
