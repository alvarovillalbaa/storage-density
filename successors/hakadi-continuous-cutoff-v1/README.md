# First-contact work at rational cutoffs

The [series-window model](../hakadi-series-window-v1/README.md) bounds
pair work for independent ±25 mV cell cutoff offsets and up to 50 mAh
of initial advance of either cell. This study retains the same domain
and trajectories but evaluates rational nominal voltages directly.

Increasing nominal voltage weakly decreases each first-contact charge.
This shortens the shared discharge at fixed advance in both cells.
The minimum of those work curves therefore weakly decreases too.
Raising the voltage increases the imposed power floor. At any positive
retained resource fraction, the lowest power-admissible nominal cutoff
therefore gives the most work. Use it at every probe, including at a
first contact that changes discontinuously with voltage.

For each fixed count the study checks rated power first. For the
requested dispatch witnesses it bisects the retention factor applied
equally to terminal work and power. The feasible and excluded retention
endpoints bound the maximum common derating. Direct quadrature and
literal first-contact scans independently check work at every probe.

[Request](../../../energy-orchestration/successors/solar-hakadi-continuous-cutoff-v1/request.json) ·
[Consumer](../../../energy-orchestration/successors/solar-hakadi-continuous-cutoff-v1/README.md)
