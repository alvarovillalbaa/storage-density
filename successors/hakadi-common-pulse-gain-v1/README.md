# EN-02 common pulse gain across two Hakadi cells

The [affine pulse study](../hakadi-affine-pulse-v1/README.md) fitted a separate
pulse gain to each specimen. This successor asks how much extra worst-anchor
voltage error is forced by one common nonnegative gain. It keeps both
independently adjustable charge translations, each shared across the two
discharge rates of that specimen, and two independent affine backgrounds.

Let `R_i` be the maximum absolute voltage residual of specimen `i` and let
`[L_i, U_i]` be the archived interval for its best cellwise fit. The primary
quantity is the minimum of `max(0, R_1 - U_1, R_2 - U_2)` over the common gain
and admissible nuisance parameters. Subtracting each cell's own baseline gives
both specimens equal weight in volts. A positive lower bound shows
incompatibility with the two archived fits, even when both nuisance
calibrations are allowed to move.

At fixed shifts, the signed chord contrasts eliminate the affine terms.
On a box of shifts, interval extrema of the interpolated source differences
relax the contrasts. Nonnegative gain permits taking the low end of the
contrast slope. A nonnegative weighted sum of up to two active contrast
lines gives a lower bound uniform in gain. The two-dimensional cover bisects
cell 1 and cell 2 in alternation. An attaining common gain and two affine
fits at a pair of legal shifts give the upper bound. The independent audit
reconstructs the rectangles from their paths, rederives the contrast lines
from the source rows and checks the exact witnesses.

The lower endpoint also bounds the minimum excess relative to the unknown
exact cellwise optima. For its upper endpoint, subtract the archived
`L_i` from the attained residuals of the common-gain witness. Both windows
are reported even if the primary enclosure reaches its subdivision budget.

Seal, capture and replay use the content hashes emitted by the first
two commands. Capture claims its destination exclusively.

```sh
python3.12 -B successors/hakadi-common-pulse-gain-v1/run_common.py seal
python3.12 -B successors/hakadi-common-pulse-gain-v1/run_common.py capture --freeze-sha256 "$freeze"
python3.12 -B successors/hakadi-common-pulse-gain-v1/run_common.py replay --freeze-sha256 "$freeze" --study-sha256 "$study"
```
