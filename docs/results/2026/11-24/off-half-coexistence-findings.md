# EN02 equilibrium coexistence at unequal mean

**Twenty of the 56 off-half views have at least three global minimizers
at the critical stiffness.** The uniform field ties with a nonuniform
monotone profile and its distinct spatial reflection. Nonuniform
minimizers immediately below the transition stay a positive distance
from the constant field. Above the critical stiffness the uniform
field is the unique global minimizer.

| Interaction | Lower mean compositions with coexistence | Count including complementary means |
| --- | --- | ---: |
| 2.01 | 0.45 | 2 |
| 3 | 0.10, 0.15, 0.20 | 6 |
| 4 | 0.05, 0.10, 0.15 | 6 |
| 6 | 0.01, 0.05, 0.10 | 6 |

The rational excursion lower bounds across these views range from
approximately 0.000692 to 0.111329 in the modeled composition fraction.
For example, at interaction 3 and mean 0.10 the composition peak
of any nonuniform minimizer at the transition exceeds 0.211329.
The bound follows from the bulk curvature and Neumann Poincaré
inequality. It does not require a computed minimizing profile.
[Exact bounds](off-half-coexistence-analysis.json)

The new mass-preserving ramp trials give a strict negative excess
energy at a positive stiffness in each open view. Two of the trials
improve the inherited lower bound. At interaction 2.01 and means
0.45 and 0.55, the critical stiffness previously had lower bound zero
and is now strictly above 2.5087 × 10⁻¹⁰. The respective excursions
toward composition one half exceed 0.0147327. The new ramps also give
explicit lower-energy fields at 52 grid states that already had a
linear instability proof. All 1,470 original state labels are retained.

All 56 off-half critical stiffness values remain enclosed by intervals.
For 36 views the current lower bound does not exceed the linear
stability boundary, so coexistence at critical stiffness is unresolved.
The four positive half-mean equality cases still have a unique uniform
minimum. The other 87 views have zero critical stiffness.
[Derivation](../../../../successors/off-half-coexistence-v1/reference.md)

Both runtimes reproduced the study and audit byte for byte. Seven
controls per runtime include eight certificate alterations. Eight
altered complete reports and twelve altered FND-01 envelopes were
rejected. The native checks replayed 824 pilot and main attempts and
recomputed 816 independent energy ledgers.

The first portable checker required the two numerically enclosed
threshold intervals of a symmetric composition pair to be identical.
In 25 of 28 pairs the inherited endpoints differ at rounding scale.
The corrected checker preserves both valid source intervals and records
their exact intersection. The frozen derivation, first study and audit
were used as captured. [First checker failure](off-half-coexistence-portable-attempt-01.json) ·
[Portable evidence](off-half-coexistence-portable.json)

The study establishes a static transition in the stated model. Exact
threshold locations, uniqueness of the increasing minimizer, physical
material coefficients, kinetic hysteresis and device performance remain
open. Storage Guard deferred fresh export and clean installation.
[Verification](off-half-coexistence-verification.json)
