# Can cubic excess entropy fit the closure shape?

The [construction study](../lfp-excess-entropy-v1/README.md) matches both
drawn closure temperatures with a cubic correction and misses the drawn
Li-poor apex composition in each branch. This successor tests the entire
quadratic and cubic correction family with positive warming curvature.

For a Li-poor critical composition `x` and closure `T`, both the
curvature numerator and its composition derivative must vanish. With
`D = T−T₀`, `p = x(1−x)`, and `N = B−1`, these two conditions fix
`a + b x = (T₀N/D−1)/p` and `b = d[(T₀N/D−1)/p]/dx`. Use them to
predict `W(y)` at the inherited Li-rich witness composition `y`. Closing
that gap by 286 °C requires `26 W(y)−T₀N(y) ≥ 0`.

The required margin is affine in `1/D` for each `x`. It suffices to bound
it at 310 and 320 °C over cells that tile the whole Li-poor composition
band. The independent audit clears the strictly positive denominator and
certifies the sign using the product form of the same margin. The proof
conditions on the same anchor branches and graphical readings as the
construction study. It leaves higher-order entropy and other phase
descriptions outside the excluded family.
