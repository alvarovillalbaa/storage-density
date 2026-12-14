# Minimum Hakadi string count after 2C discharge

The [history study](../hakadi-charge-history-v1.0.1/README.md)
excludes the selected 80-, 81- and 82-string cases when both
recharge traces must follow a 2C discharge. This experiment
asks whether adding strings supplies the same fixed terminal
power and 1 W reserve at 4.0760 V and 4.0400 V per cell.
The ten-second windows, four fixed-quarter current tests
and bounded static voltage and current biases carry forward.

With the same voltage and current constraints, increasing
the number of strings decreases the required power of one
two-cell pair. A witness thus certifies all larger counts.
An excluded count rules out smaller counts under the same
cap and also under tighter caps. Start with the verified
exclusions and then test at doubling increments. Close the
minimum by bisection once a witness is found. If the
128-string ceiling or subdivision budget leaves the minimum
uncertain, report the certified bounds and the unresolved probes.

For each trial the inherited quarter-current solver covers the
voltage-eligible continuous start intervals. Exact quadratic
current bounds and cubic Bernstein power bounds exclude
boxes of possible starts. A witness supplies exact start
times, per-quarter average currents, bias-adjusted charge power
and a voltage peak for each trace. The audit rereads source
rows and recomputes the window statistics with the literal
integrator and the opposite sweep order.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-count`
from the repository root with the freeze and study hashes.
The pair uses separately recorded traces and the calculation
concerns the fixed-start charge screen. Available power along
the connected pack's stock trajectory is an empirical question.
