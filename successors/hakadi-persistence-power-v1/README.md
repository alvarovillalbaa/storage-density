# Joint power and work with sustained first contact

The [persistence study](../hakadi-cutoff-persistence-v1/README.md)
retains the original work accounting while changing the cutoff rule.
This successor recomputes power from the sum of the two reconstructed
voltages at the inherited fixed reference current. Each cell stops
when its low-voltage interval lasts the prescribed equivalent time.
All initial advances precede the low-voltage intervals being used.

Lower thresholds can only delay the stops. The lowest admitted
threshold in each cell therefore gives the longest prefixes to search
for a power minimum. If those prefixes end at charges (Q_1,Q_2),
the admissible two-cell coordinates satisfy
(0\le q_i\le Q_i) and (|q_1-q_2|\le 0.05\) Ah. The
coordinate difference is the permitted opening advance. Separate
voltage minima give a lower bound. If their charge coordinates
lie in the strip, they also form a joint witness. When they do
not, clipping one coordinate to the strip gives an admitted upper
bound on the minimum. The method retains such enclosures.

The highest admitted thresholds still give the shortest prefixes
and least work across the two maximum-advance directions. Increasing
nominal cutoff can only increase the worst power and decrease
worst work. At each cutoff, take the larger of the power and work
requirements divided by their corresponding nominal resources.
A proof of which requirement binds discards one side of the
cutoff bracket. Evaluated points give an attainable resource bound.
The best possible power at the right bracket endpoint and the best
possible work at the left endpoint give a lower bound on the minimax
requirement. This argument allows jumps.

The power estimate is tied to the archived voltage trajectories and
the selected reference current. It leaves charge acceptance, converter
voltage limits, transient plant behavior and physical protection open.
