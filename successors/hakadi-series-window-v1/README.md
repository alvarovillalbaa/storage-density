# First-cell cutoff in a reconstructed Hakadi series pair

The [source archive](../hakadi-sodium-voltage-window-v1/README.md) contains
separate terminal voltage and current logs for specimens 1 and 2 at the 1C
and 2C labels. Within a rate, the series model passes the same extracted
Ah through both traces and stops when the first cell reaches its cutoff.
Each trace retains the source study's time-linear voltage and current.
The floor $2(c-0.025)I_{\min}$ uses the smaller recorded current across
the two traces as a fixed reference for the reconstructed pair. It is an
accounting floor for this model.

The declared mismatch advances one opening by up to 50 mAh within that
trace. At each cutoff from 2.05 through 3.725 V, either cell can have a
different threshold in the continuous ±25 mV band. Let $q_i$ be its
unshifted first-contact charge and $s_i$ its advance. The stop is
$m=\min_i(q_i-s_i)$, with pair work
$\sum_i[W_i(s_i+m)-W_i(s_i)]$. Every admitted opening precedes
first contact.

With the advanced cell limiting, pair work decreases with advance
because it drops a positive-voltage prefix and shortens the other
cell's discharge. With the unadvanced cell limiting, the derivative is
the advanced cell's voltage at its new stop minus its voltage at the
new opening. The method checks that this difference stays negative
using an opening minimum and a later voltage maximum. The proof uses
the earliest contact in the registered cutoff domain. Work is monotone
in the stop charge, so equal upper cutoff endpoints give the earliest
case and equal lower endpoints the latest. The exact continuous worst
work occurs at one of the maximum-advance directions and the best work
at zero advance. A separate auditor reconstructs those inequalities and
the contact points from native samples.

Stranded work is energy the other cell could still deliver to its own
cutoff if discharged separately, starting from the same advanced
opening. Its worst case pairs the earliest possible limiting-cell
contact with the latest survivor contact and advances the limiting
cell maximally. Both possible limiting cells are checked.

The study compares terminal accounting on two measured specimens.
Actual imbalance, current mismatch, balancing, electrical losses,
protection, and thermal interactions in a connected pack are open.
