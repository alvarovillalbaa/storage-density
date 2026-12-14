# Rebase the post-2C recharge to earlier cycle origins

The [recharge progress study](../hakadi-charge-2c-progress-v1/README.md)
excludes a common cumulative series-current origin at the
two recorded recharge starts. This successor tests earlier
origins in the same commit-pinned files, at the beginning
of each measured 2C discharge and at the beginning of each
preceding charge. Integrate signed current through every
recorded stage and bridge to the first recharge sample.
Translate the prior paired projections by the difference
between the two integrals.

The nominal calculation uses piecewise-linear current
between every sample. The bias interval extends the prior
static current offset to the included earlier phases. A
transition sensitivity keeps the interpolated increments
within stages and replaces every interval crossing a step
or mode change with a conservative signed charge interval,
using the declared magnitude of 4 A. The differences include
the uncertainty from both traces. This measures how much
remains after giving each recorded crossing the most favorable
current sign.

Equal net terminal charge from the chosen origins is necessary
for one unbranched series-current history. A strictly positive
outer lower bound excludes the corresponding common origin
for every pair in the inherited power screen. Translating the
inherited robust witness quantifies the discrepancy for a known
pair. Both calculations refer to recorded histories. The
physically aligned origin and usable energy remain separate
empirical inputs.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-cycle-origin`
with the freeze and study hashes. The audit uses an alternate
CSV reader, decimal parsing and exact integration of each
interval average, and rechecks the chronology and offset
arithmetic from the pinned source bytes.
