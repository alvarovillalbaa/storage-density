# Recharge power at fixed opening-charge allowances

The [minimum-offset study](../hakadi-charge-2c-origin-offset-v1/README.md)
fixes the 83-string pack power and minimizes the difference of the
opening charge coordinates. This successor fixes an allowance on that
difference and bounds the largest worst-corner mean terminal power
over the two archived, continuous 10 s post-2C recharge windows.
The offset is the magnitude of the signed cell-1-minus-cell-2
opening charge at the preceding discharge origins.

The search screens every start pair capable of at least 900 W to
resolve the vicinity of the inherited 913.733 W pack target. A witness
at or above 900 W and a complete upper enclosure bound the full-domain
maximum. If the screen excludes every eligible pair, the result is
strictly below 900 W or the feasible set is empty. The screen does not
estimate a lower-power maximum in that case.

For each voltage-eligible pair of start boxes, outer bounds on the four
quarter currents and two charge coordinates give necessary conditions
for matching. The nearest point to zero in the difference of the two
charge intervals supplies a lower bound on the required absolute
offset. The cubic controls enclose the sum of mean terminal powers
across the whole box. A priority queue splits boxes by their power
upper bound. Exact start pairs at endpoints and midpoints give feasible
lower bounds. The calculation stops at a 0.01 W bracket when attained,
an exhausted cover or the registered subdivision budget.

The literal replay reconstructs current means and charge integrals
and uses direct cubic sampling for the power bounds. Charge-coordinate
matching uses admissible bias and phase-transition charges. Window
power, voltage and quarter-current feasibility hold at the inherited
worst static corners. The archived phases have nominal channel timing.
The result has no physical shared stock or synchronized string trajectory.
