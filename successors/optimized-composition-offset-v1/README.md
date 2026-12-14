# Optimizing the potential offset at unresolved coexistence cases

The inputs are the [previous full-span certificates](../complete-composition-path-v1/README.md)
and every still-unclassified point in the registered free and periodic
grids. Complementary means and the exact periodic factor of four reduce
the sixteen open grid cases to six free-equivalent stiffness targets.

For a box of minimum and maximum compositions, evaluate the same bound
`sqrt(2b)/π * ∫sqrt(H) − A`, with affine tilt `t` and nonnegative shifted
potential `H = f(x) − f(m) − t(x−m) + A` on the allowed composition span.
The offset `A` can exceed the value needed to make the lower enclosure
nonnegative. For fixed tilt, the bound is concave in the offset. The
derivative of its integral on a cell of width `Δ` is
`Δ / (sqrt(H_left) + sqrt(H_right))` for the affine lower chord.
Bisection on this derivative proposes a second offset when the minimum
offset fails. The actual proof uses exact directed arithmetic.

Each cell's square-root integral is enclosed using the exact mean
of the square root of an affine potential. If the endpoint roots
are `u,v`, that mean is `2(u²+uv+v²)/(3(u+v))`, with the continuous
zero limit. Round roots and the result down. On smaller rectangles,
restrict the predecessor's lower chords by directed interpolation.
Each new chosen tilt, offset and interval is audited using an
independent logarithm enclosure and integer arithmetic.

The search examines the boxes with the largest previous sufficient
stiffness first and varies the tilt near the active predecessor slopes.
If a box fails certification, bisect its longer extent and repeat
to the registered depth. A target passes only if every required box
has a proof. A failed search retains its attempted proof tree and leaves
the original classification open. These are geometric, static
free-energy comparisons at fixed inventory. Kinetic and material
parameters need separate measurements.
