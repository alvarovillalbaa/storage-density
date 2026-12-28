# First qualifying moving-average duration on a 100 ms grid

The [moving-gap study](../hakadi-charge-rolling-gap-v1/README.md)
excluded the 1 and 2.5 second moving means for all three
selected charge configurations. This study tests durations
from 0.1 to 10 seconds while retaining the same reserve,
caps, fixed-quarter condition and bias bounds.

The search covers the grid without assuming monotonic
feasibility. If a duration divides a longer excluded
duration, the shorter duration is excluded by partition.
Every longer mean is an average of the shorter means,
each of which would have to meet the same tolerance.
The numerical checks use exact power bounds and the
extrema of the translated moving mean difference.

Each reported feasible duration has a rational witness.
Grid points that remain unresolved retain that status.
Claims concern the declared archive model.
