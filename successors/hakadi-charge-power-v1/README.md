# Terminal charge power in the Hakadi static tests

Use the four original files behind the
[discharge-window study](../hakadi-sodium-voltage-window-v1/README.md).
Each includes a post-discharge recharge. This study keeps that complete
observed phase from its first to its last native sample. The 1C and 2C
labels refer to the preceding discharge. Compressed originals retain
the exact bytes published in the [CC0 archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130).

Between adjacent samples, terminal voltage and current are linear.
Their product is quadratic. Integrate signed current and power and check
the knots and each stationary point of the power curve. For ten-second
mean power, evaluate full windows at every native start in range and add
the last admissible start. A continuous window start is at most half the
largest intervening gap from a tested start. The derivative of the window
mean is bounded by the range of instantaneous power divided by window
duration. Combining those facts gives an exact enclosure for the largest
continuous-window mean power. A separate auditor uses literal samples
and exact Simpson integration over each quadratic segment.

Give each cell the greater charge-power ceiling from its two traces.
The sum bounds a pair even if the cells reach their highest powers at
different times. It gives a generous necessary condition for a modeled
series pair whose individual cells stay within those envelopes. The
archive supplies room-temperature terminal observations from two cells.
Simultaneous charging, a usable charge window at an arbitrary state of
charge, calibrated measurement errors and a pack charge limit remain open.
