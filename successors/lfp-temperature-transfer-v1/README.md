# Temperature transfer of the two frozen LiₓFePO₄ free energies

This study keeps both 260 °C fits fixed. The quartic comes from the
[minimum contact displacement](../lfp-quartic-tolerance-v1/README.md).
The quintic comes from the
[nominal Figure 6 contacts](../lfp-gap-topology-v1/README.md).
Both fits establish supporting tangents at 260 °C. The new benchmark
uses the peaks of the two coexistence domes in the same published
diagram. These readings were not used to fit either branch. They come
from the drawn curves and have no statistical interpretation.
[Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

With absolute reference temperature `T₀ = 533.15 K`, write
`g/(RT₀) = (T/T₀)s(x) + P(x)`. The excess energy in J/mol stays
fixed while ideal site entropy changes its contribution with absolute
temperature. Let `B(x) = −x(1−x)P''(x)`. The curvature criterion is
`x(1−x)g''/(RT₀) = T/T₀ − B(x)`.

Increasing temperature adds a strictly convex function to the
260 °C model. Every supporting point stays supporting, including
the four original coexistence endpoints. Any remaining miscibility
gap is restricted to one original gap interval. If the branch
still has negative curvature inside that interval, the homogeneous
state there lies above a mixture. If the branch is convex on that
interval, its tangents support it inside the interval. The tangent
at either endpoint bounds the function on the outside of that
endpoint and the tangent at an interior point lies below this bound
on the corresponding side. Thus the original gap has closed globally
at `T/T₀ = max B(x)` on its interval. The proof uses the enclosed
maximum inside each original gap, including the contact uncertainty
of the quartic fit.

The main calculation uses rational Bernstein bounds on the derivative
of `B` across a binary partition. Each gap must have a positive
derivative region followed by an enclosure of a maximum and then a
negative derivative region. Strict negative second derivative on the
middle region proves uniqueness. This bounds the temperature and
composition of closure throughout the inherited coefficient
enclosures. A separate audit computes Bernstein coefficients from
symmetric products of interval endpoints.

As a sensitivity, replace `T/T₀` with
`1 + λ(T−T₀)/T₀` for `λ>0`. This preserves both 260 °C fits.
For each dome, find the range of common warming rates that could
put its closure inside the graphical temperature band. Disjoint
required ranges exclude all single-rate adjustments for that fit.

The calculation assumes one homogeneous scalar branch, ideal
site entropy and the stated temperature law. The drawn dome peaks
provide an out-of-fit comparison in the same source. The result
does not identify the material's excess entropy, diffraction
uncertainty, particle-size effects, kinetics or device performance.
