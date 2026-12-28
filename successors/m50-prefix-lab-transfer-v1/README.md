# Using early LG M50 measurements to transfer usable energy between labs

Reuse the six Stanford and three Chen LG M50 discharges already
matched near 5 A and at a nominal 25 °C chamber setting. Predict
delivered energy to seven cutoffs from 3.6 to 3.0 V. The target
measurements available for prediction end at the first 3.7 V
contact. Evaluate later measurements as outcomes. Run the transfer
in both directions and include a same-lab leave-one-cell-out reference.
[Stanford archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Chen archive](https://zenodo.org/records/4032561)

The absolute model takes each donor's energy from the first logged
sample to the requested cutoff. The additive model uses the
target's measured energy through 3.7 V and adds the donor's energy
from 3.7 V to the requested cutoff. The scaled model multiplies
that donor increment by the ratio of target to donor energy
between 3.9 and 3.7 V, then adds the target prefix. Each final
prediction is the median over complete donors. A missing required
observation retains an unscored role.

Use the first contact on each piecewise-linear voltage trace and
integrate the product of affine current and voltage in time. Record
the exact result and the work at the neighboring samples. Propagate
those work brackets separately to bound the predictions and their
errors. A prediction has a sampling-robust gain over another if its
worst absolute error lies below the other's best absolute error
under these brackets. This is a conservative comparison on these
data and a specified reconstruction.

The discharges share a nominal temperature setting and approximate
terminal current. Cell history, rest protocol, measured temperature,
and instrumentation differ. The earlier results on these specimens
were available when this protocol was set. Independent production
lots, prospective application, and pack performance remain open.

Seal with `python3.12 -B run_prefix_transfer.py seal`, then use
`capture --freeze-sha256 PIN` once. Replay with `replay
--freeze-sha256 PIN --study-sha256 HASH`. Run
`audit_prefix_transfer.py` with both pins for an independent
Simpson integration and forecast audit.
