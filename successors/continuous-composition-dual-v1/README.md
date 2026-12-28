# All-profile certificates at the remaining coexistence targets

The [preceding witness study](../relaxed-composition-witness-v1/README.md)
leaves two stiffness targets up to complement and periodic scaling.
This study tries to exclude all admissible nonuniform profiles at
those stiffnesses in the unchanged regular-solution model. It keeps
the earlier lower-energy witnesses. The finite-domain square-gradient
context follows the existing model. [Burch and Bazant](https://pubs.acs.org/doi/10.1021/nl9019787)

The preceding full-span proof covers a profile by an interval for its
minimum and one for its maximum. The proof here reuses complete
certificates from both earlier searches at their certified stiffness.
It also tests the
[spectral inequality](../coexistence-brackets-v1/reference.md) using the
entropy coefficient restricted to each box's maximum composition.
That inequality compares the negative part of the mean-zero profile
with its first cosine mode and the higher-mode remainder.

The remaining boxes use the
[tilted transition inequality](../optimized-composition-offset-v1/README.md).
The lower bound is jointly concave in the tilt and potential offset:
the square root is concave on the nonnegative shifted potential, and
the offset cost is linear. A floating chord surrogate proposes the
offset by derivative bisection and the tilt by golden-section search.
Only rational certificates on a denser composition mesh decide
positivity. An offset computed from the rational floors makes the
potential nonnegative over the whole permitted composition range. Its
integral uses the directed square-root formula for each affine chord.

If a box fails certification, split its longer extent up to the
registered depth. A target passes when the retained and new
certificates cover every box. A failed target remains open and permits
a separately recorded higher-stiffness attempt within its bracket.
All conclusions concern the static one-dimensional energy at fixed
inventory. Physical coefficients and kinetics require other evidence.
