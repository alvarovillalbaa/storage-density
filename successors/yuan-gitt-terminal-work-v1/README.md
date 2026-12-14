# Terminal work over equal-charge windows in the Yuan and Stein archive

Use the same five pairs of nominal commercial cell types from
the [campaign comparison](../yuan-gitt-campaign-transfer-v1/README.md).
Keep both branches of all ten runs with either
30-minute or three-hour rests and retain every pulse, including
the shortened ones. Use the recorded step-local capacity in Ah
and energy in Wh. Exclude the separate preparation discharge and
the rest rows from the work sums. [Yuan and Stein archive](https://zenodo.org/records/17201475)

For a matched type, define the common support as the smallest
charge or discharge throughput of its two runs. Compare one
quarter, one half, three quarters and all of that support. For
each run, take the last requested amount from the charge branch
and the same amount from the beginning of discharge, using the
recorded polarity switch as the common origin. Combine complete
pulse work from the last row of each pulse. At a partial-pulse
boundary interpolate recorded cumulative work linearly against
capacity between the enclosing samples. An exact archived knot
uses its own recorded value.

Report delivered and input terminal work, their ratio and the
mean terminal voltage difference over each equal-charge window.
Keep the whole-branch charge and work ratios and the signed
long-minus-short differences. These equal-throughput comparisons
refer to observed terminal work. Matching passed charge does
not measure stored energy or establish an identical state of
charge at the two endpoints. Rest duration, history, specimen
identity and temperature behavior may differ by campaign.

The audit reconstructs every pulse and each partial boundary
from the archived rows using a separate decimal parser and a
linear scan. It also integrates the sampled voltage with
respect to capacity over each full pulse by trapezoids and
reports the largest disagreement with the logged pulse energy.
Both paths use the same capacity channel. No true electrical
efficiency, heat generation or pack comparison is inferred.

Before sealing, format review checked column names and the
first two rows of one pulse per polarity and campaign.
