# Minimum recharge voltage cap at fixed opening-charge allowances

This successor narrows the cap interval between 4.0400 V and 4.0760 V
from the [fixed-allowance power study](../hakadi-charge-2c-offset-power-v1/README.md).
It uses the same 83 two-cell strings and the two archived post-2C
10 s recharge windows. The two opening-charge allowances are 148 and
150 mAh at the preceding discharge origins. Each is tested at the
inherited base terminal power and at the base power plus 1 W reserve.
The voltage cap is on a 0.1 mV grid per cell. Start times are continuous.

A lower cap changes which windows are admissible. For each case the
verified higher-cap witness supplies an initial upper voltage tick. The
verified 4.0400 V exclusion supplies the initial lower tick. The
start-pair cover uses that upper cap and the same bounds on minimum
power, fixed-quarter current mismatch and charge-coordinate alignment.
An admissible pair can only lower the incumbent cap if its two peak
terminal voltages, including the worst static bias, both fit below it.

On each start interval, both window endpoints move along single linear
voltage segments. Their minima and the maximum archived voltage on the
intersection of all windows give a lower bound on every window's peak.
The larger bound from the two cells, rounded upward to the grid, lets
the search exclude whole boxes even when exact power or offset varies
inside them. Exact candidate starts supply the attaining witnesses.
The queue is ordered by its minimum possible voltage tick. If it has
no competitive box, the preceding grid tick is excluded. If the bound
overlaps the best attained tick at the subdivision budget, preserve
the unresolved bracket.

Literal verification reconstructs source integrals, uses direct cubic
samples for the power bounds and checks the attaining peak against
the archived piecewise-linear voltage. It confirms the same
voltage, current, power and charge-coordinate conclusions. This is
an archive-based sizing comparison. Synchronized series current,
dynamic sensor error and recharge along the dispatch stock trajectory
remain unverified.
