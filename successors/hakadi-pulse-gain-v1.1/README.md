# Exact direction of the pulse gain effect

The [first study](../hakadi-pulse-gain-v1/README.md) found an attaining
witness with zero pulse gain in each case. This follow-up tests whether
zero is the unique best gain for every admissible shared charge shift.
It retains the original shift covers, source bodies and four cases.

On each shift interval, keep every anchor that could maximize the
unscaled sustained voltage difference using its upper bound and the
largest lower bound among anchors. Keep every possible minimum by
the corresponding reversed test. Bound the smallest difference of
pulse predictions between any possible minimum anchor and any possible
maximum anchor. If that difference has a positive bound d, the
same two actual voltage extremizers at any shift in the interval give
half-range error at gain g of at least the zero-gain error plus g·d/2.
This proves strict increase relative to zero gain for every g > 0.

If needed, bisect a shift interval at most eight times along each
branch. Retain all terminal signs. The literal proof reads the raw static
curves again, uses the independently verified pulse interpolants from the
first study, and enumerates exact charge knots from both static curves.

The probe concerns the two specimens, eight anchors, two response windows
and shared shift model. A zero coefficient in this comparison provides no
estimate of physical cell resistance.
