# Sharp upper work bound for guarded series bypass

This EN‑02 study extends [first-cut headroom](../stanford-bypass-headroom-v1/README.md)
to incremental work at the converter input. Both policies use the same
guarded cutoffs on the same recorded stand-alone curves. The ordinary string
stops at the first cutoff or the converter floor. The bypass string keeps
surviving cells at the recorded charge coordinates and also stops at the
first converter floor event. Work through the first event is common.

Fix the first cutoff charge. Postponing any later removal raises the net
voltage pointwise because cell voltages are positive and the modeled loss is
nonnegative. It also cannot hasten the floor trip. Before the earliest
latest cutoff, removing a single eligible cell and setting every other
cutoff to its latest value dominates the schedule obtained by removing that
cell with any additional simultaneous removals or earlier later removals.
At the earliest latest cutoff all cells that have reached their latest
cutoff must be removed. The all-late schedule dominates there.

For each candidate first cell, a fixed voltage trajectory after removing
it has runs strictly above the converter floor. Across the same run, the
first floor trip and later work are fixed. Advancing the first cutoff
reduces the remaining work by the integral of positive net voltage. Thus
the leftmost admissible point in each run gives its supremum. The exact
partition retains open first-passage edges and excludes equality at the bus
floor. An open left edge gives a limit, tested independently by a reverse
integral over raw measured chords and an admissible nearby schedule.

The result is an upper bound over readout biases. It uses instantaneous,
permanent bypass and a constant drop per removed cell. Connected operation,
minimum positive recovery, current changes and switching losses remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_work.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_work.py --freeze-sha256 <recorded-pin>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-bypass-work-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-bypass-work-verification.json)
