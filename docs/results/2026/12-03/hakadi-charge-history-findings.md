# Hakadi recharge feasibility by preceding discharge label

The three pooled start-time limits are attained by recharge
traces recorded after **1C discharge in both cells**. When both
traces must follow **2C discharge**, all three configurations
fail the joint quarter-current and power screen even at zero
start offset. One mixed case is feasible. At 82 strings and
4.0400 V per cell, the trace following 2C for cell 1 and the
trace following 1C for cell 2 attain **±22.4 ms per trace**.
The next 0.1 ms grid tick is excluded.
[Pooled comparison](hakadi-charge-start-jitter-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

| Parallel two-cell strings | Cap per cell (V) | Cell 1 / cell 2 after 1C / 1C | After 1C / 2C | After 2C / 1C | After 2C / 2C |
|---:|---:|---:|---:|---:|---:|
| 80 | 4.0760 | ±23.0 ms | Excluded at zero | Excluded at zero | Excluded at zero |
| 81 | 4.0400 | ±10.5 ms | Excluded at zero | Excluded at zero | Excluded at zero |
| 82 | 4.0400 | ±28.2 ms | Excluded at zero | ±22.4 ms | Excluded at zero |

The bounds use the 100 µA limit in four fixed quarters,
±10 µA independent current bias, ±50 µV independent voltage
bias and the TalTech terminal requirement of 912.733498 W
plus 1 W, rounded here. At 82 strings the two 2C-labelled traces
can supply at least **927.380 W** in the voltage-and-power
screen, rounded down, when each trace selects its own best
window independently. Imposing the quarter-current limit
eliminates every pair at the same cap and power floor.
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

Of the twelve cases, four have a closed maximum on the grid
and eight are excluded even at zero. The 80-string 1C / 2C
case is excluded by power alone. The other seven exclusions
come from the joint quarter and power screen. The comparison
reuses four traces from two cells. The mixed result is specific
to the ordered cell roles. Isolating a discharge-rate effect
would require replicated, matched trajectories.

The local trace indexes in each restricted search refer to
that row's `archive_trace_indexes` in cell order. The inherited
1C / 1C witnesses are indexed in the pooled study.
[Exact results](../../../../successors/hakadi-charge-history-v1.0.1/results/study.json) ·
[Method and preserved first failure](../../../../successors/hakadi-charge-history-v1.0.1/README.md) ·
[Replay and audit](hakadi-charge-history-verification.json) ·
[EN-03 application](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-history-sizing.md)
