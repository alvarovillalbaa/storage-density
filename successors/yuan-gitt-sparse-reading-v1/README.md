# Finite-rest forecasts with one or two arbitrary readings

The [prefix study](../yuan-gitt-prefix-bounds-v1/README.md) uses
all observed prefix values with an independent ±1 mV allowance.
This successor allows up to one or two readings in the prefix to
be arbitrary and retains the original allowance on all other
readings. It keeps all 200 rests, the six delays and the same
monotone-concave relaxation shape.
[Yuan and Stein archived measurements](https://zenodo.org/records/17201475)

For a fixed set of retained readings, the least concave majorant
of the running lower bounds either reveals a conflicting chord
or gives an attainable minimum with a flat continuation.
The maximum is certified by an earlier lower bound and a later
upper bound. Every certificate records the original reading that
supplies each running lower bound.

When a prefix is impossible, every feasible further deletion
set must remove a reading that supports the conflicting chord.
For a feasible prefix, a strictly better endpoint must remove
a reading that supports its active bound. Branching only on
these readings covers all possible improvements. Each bound
keeps its own deletion mask and attainable endpoint curve.
A removed first sample leaves the prior segment unconstrained.
The witness can extend to time zero at the slope of its first
segment.

The set of possible endpoints is a union over compatible masks.
Its outer bounds determine the worst-case midpoint halfwidth.
The held-out check separately asks for a compatible mask whose
voltage interval intersects the measured endpoint allowance.
No held-out measurement participates in the forecast search.

The audit checks every visited chord and curve against the
literal prefix voltage, then uses those certificates to rule out
better extrema. Exhaustive small instances compare the pruning
rule with every admissible deletion mask. The source remains a
within-rest comparison across repeated specimens. The study
treats sparse bad readings as a model assumption.
