# Recharge start-time margin with one opening-charge correction

This successor adds independent constant start shifts to the two 10 s
post-2C recharge windows used in the fixed-allowance grid-voltage study.
It keeps 83 parallel two-cell strings, both logged traces, the same
nominal channel alignment, and the same voltage and current biases.
The two caps are 4.0600 V and 4.0760 V per cell. The two requirement
corners are 148 mAh with the full 1 W terminal reserve and 150 mAh with
the base terminal power. Their order covers intermediate requirements.

A pair of nominal starts and one signed opening-charge correction must
work for every independent change in the starts in the closed radius.
For each fixed pair of actual starts, alignment means that the two
inherited net-charge intervals overlap after applying that correction.
The intervals incorporate the earlier transition and static bias
enclosures. At any actual start, both ends of each interval increase
with the recharge coordinate. The robust correction interval therefore
has lower endpoint `L2(late) - U1(early)` and upper endpoint
`U2(early) - L1(late)`. Its intersection with the allowed correction
range must be nonempty. The common charge in the overlapping intervals
can differ between timing realizations.

The solver intersects the nominal start domain with the voltage-safe
intervals eroded by the radius. Exact quarter-average extrema cover all
shifted starts. Polynomial Bernstein bounds enclose minimum terminal
power. For a box of candidate nominal starts, the least restrictive
possible opening correction endpoints, current mismatch lower bounds
and power upper bounds can exclude the entire box. The search brackets
each largest radius on the 0.1 ms grid. Witnesses certify smaller radii
at the same nominal starts. Exclusions also apply to larger radii.

Literal replay reconstructs the source integrals and voltage peaks and
derives the power bounds from independent cubic sample evaluations.
These are deterministic archive-interpolation bounds. Physical timing,
the actual charge state and simultaneous series recharge still require
separate evidence.
