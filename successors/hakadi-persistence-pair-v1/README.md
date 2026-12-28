# Which cell-level trigger changes reach the pair?

The [persistence experiment](../hakadi-cutoff-persistence-v1/README.md)
retains all dwell intervals and isolated points where either voltage-side
trigger changes. This follow-up compares the work of the entire series
pair on that exact partition. One cell can change its trigger time while
the other cell still stops the pair.

On each piece and voltage side, both maximum-advance directions have
one affine stop charge. Each work curve increases as that charge expands.
If the end work of one direction is less than the start work of the other,
the former is the minimum across the entire piece. If the same direction
wins on both sides, equality of the pair stop charges proves exact equality
of the energy. Different pair stops bound the jump by their charge difference
times the minimum and maximum summed terminal voltages between the two
stops, over the complete dwell piece. The audit reconstructs these
intervals with independent integration.
