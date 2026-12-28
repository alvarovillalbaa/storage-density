# Hakadi recharge by preceding discharge label

The [pooled start-time study](../hakadi-charge-start-jitter-v1/README.md)
lets each cell use either of its archived recharge traces. This
successor fixes each cell to its recharge following a 1C or 2C
discharge and evaluates all four ordered pairs of labels. It
asks whether the previous numerical radius carries over when
the preceding discharge label is known.

Each cell's voltage-constrained maximum 10 s mean power is
enclosed over the complete interpolation. The sum of both
cell maxima is an upper bound on the pair, even allowing
each observed window to start independently. A pair below
the required power at zero radius is excluded at every
nonnegative radius. The corresponding ceiling implies a
power-only lower bound on the number of strings. A current or
timing constraint can raise that lower bound.

Each restricted stratum is a subset of the pooled starts.
If the pooled maximum's witness belongs to the stratum,
its attainment and the pooled next-tick exclusion close
the grid there. The other strata receive a separate
zero-radius quarter-current search. Any that pass are tested
up to the pooled bound with the same radius solver. Bounds
remain open if the solver exhausts its subdivision budget.

The audit uses the literal source parser and alternate exact
integration. It repeats the per-cell power enclosures and
confirms each stratum's outcome against the byte-pinned
pooled proof. Run `tools/verify_hakadi_quarter_exact.py
--charge-history` with the freeze and study hashes to replay
from the repository root.

One recharge trace exists per cell and label in this archive.
The comparison describes those observations and the effects
of restricting their use. It supplies neither a causal C-rate
estimate nor a time-aligned discharge-to-recharge trajectory.

Version 1.0.0 stopped before its first case completed because
its adapter passed the inherited quarter-current tolerance to
the wrong argument. Version 1.0.1 corrects the call and pins
the [first failure](../hakadi-charge-history-v1/results/failure.json).
The archive, constraints and decision rules are unchanged.
