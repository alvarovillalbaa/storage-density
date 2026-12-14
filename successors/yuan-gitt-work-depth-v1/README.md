# Terminal work difference at every matched charge depth

Extend the [four-window terminal work study](../yuan-gitt-terminal-work-v1/README.md)
on the same ten archived runs and 400 pulses. Keep piecewise-linear
interpolation of recorded energy against recorded capacity. Start at the
polarity reversal and extend by equal charge into the end of the charge
branch and the start of the discharge branch. Each type uses the earlier
common charge limit across both campaigns.
[Yuan and Stein archive](https://zenodo.org/records/17201475)

For depth q, define the terminal work deficit as input work minus output
work. Divide by q to obtain a mean gap in millivolts. Compare the gaps
between campaigns, positive when the three-hour run has the lower deficit.
The work curves are affine between successive merged sample knots. A gap
divided by q is monotone or constant there, so the exact endpoints and the
right limit at zero bound the gap at every positive depth. Where a
comparison crosses zero, solve on the affine work difference. Report the
fractions of the common support with positive, negative and equal gaps.

With fixed independent voltage offsets of magnitude at most b on each of
the four work branches, a single-run gap can move by 2b and the
between-campaign gap by 4b. Both bounds are attained by choosing the
appropriate signs. Check the nominal and ±5 mV per-branch cases.
A shared offset within each run cancels on equal charge. The offsets act
on the already recorded energy by adding offset times passed charge.
Capacity, pulse position and sample work interpolation stay fixed.

The main calculation constructs forward branch ledgers and merges the
charge-depth knots. The audit reads pulses independently, lays out the
charge branch backward from reversal and uses binary search with
barycentric interpolation. Both check the parent at all 40 windows and
digest all coordinates and four work values. Unit fixtures cover depth
zero, an exact crossing, an equality interval and fixed bias limits.

This retrospective account uses matched logged charge and an assumed
constant voltage-error model. The archive does not establish those error
limits, common state of charge, irreversible heat, efficiency of a closed
cycle or a causal effect of the rest schedule.
