# Exact cutoff search along late boundaries

This execution uses the [registered physical comparison](../nasa-cutoff-throughput-v1/README.md).
It replaces the more costly search over global boundary arrangements
with independent sweeps along the closed late boundary of each
event. The [execution protocol](protocol.json) records the candidate
order and tie handling.

At fixed mixture, raising inverse magnitude preserves all censor and
earliest-time constraints. Any nonempty set of events that can be
timed is therefore feasible at the smallest late boundary of those
events. This holds with the original strict inequalities and point-only
intersections. For a chosen late boundary, an event's eligibility is
the intersection of at most four affine inequalities on each interval
between active envelope kinks. Merge adjoining eligible intervals
for one event before counting intersecting events, so a shared kink
contributes once. Sweep the resulting intervals to find that boundary's
global optimum. The largest count over every late boundary is the
exact family maximum.

From this directory, use the freeze digest in the
[owner receipt](../../docs/results/2026/11/25/nasa-cutoff-throughput-verification.json).

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_anchored.py replay --freeze-sha256 <recorded-freeze-sha256>
```
