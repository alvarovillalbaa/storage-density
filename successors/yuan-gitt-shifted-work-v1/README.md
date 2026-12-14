# Terminal work on shifted matched-charge windows

The [preceding study](../yuan-gitt-work-depth-v1/README.md) compared
equal amounts of charge on both sides of the logged polarity reversal.
It used only intervals that start at zero on that coordinate. Here
the same two work curves for each run are compared over every common
interval `[a, b]`. Start and end can lie between samples. The inherited
support stops at each type’s smallest branch limit across both runs.
[Yuan and Stein archive](https://zenodo.org/records/17201475)

Let `F(q)` be the cumulative charge work minus discharge work, as a
function of logged charge depth in Ah. The mean gap on `[a, b]` is
`1000 * (F(b) - F(a)) / (b - a)` in mV. Nominally a missing strict
deficit corresponds to `F(b) <= F(a)`. Under independent fixed offsets of
±5 mV on each branch, it corresponds to the same inequality for
`F(q) - 0.010*q`, since the two offsets can lower the gap by 10 mV.
Both directions use the same logged amount of charge and the inherited
piecewise-linear interpolation of cumulative terminal work.

The longest interval with a nonpositive adjusted gap can be taken with
at least one endpoint at a sample knot or support boundary. For any pair
of affine segments, the distance is a linear objective and the gap is a
linear constraint on the two endpoints. A maximizing vertex of their
feasible polygon therefore touches the boundary of the segment pair.
Scan each direction to find the earliest eligible counterpart to each
fixed knot. For an interior crossing, solve on the affine segment that
first reaches the threshold. Return exact rational coordinates. A zero
length indicates strict positivity for every positive-width interval.

The audit reconstructs the branches from the archive using the
preceding independent reader. For reported width `w`, it checks
`F(a+w) >= F(a)` at the union of the original knots and shifted knots
on the start domain, using adjusted work in the bias case. It also
requires every knot strictly after `a+w` to exceed `F(a)`, using suffix
minima. Between neighboring partition points those conditions extend
by affine interpolation, including endpoints that fall between knots.
A nonpositive witness at width `w` then establishes the exact boundary.

The work is terminal energy from ten archived runs. Conclusions apply
to the logged charge coordinate and interpolation model. The data leave
state of charge equivalence, instrument error and pack-level efficiency
unresolved.
