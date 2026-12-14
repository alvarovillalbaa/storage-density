# Common minimum work retention across four recorded discharges

This follow-up uses the four pinned Hakadi discharges after inspection of
the six nominal cutoffs. The selected retention targets are 80% and 90%
of each trace's own work through 2.0 V. Find the greatest common nominal
cutoff compatible with each target on the recorded curves.

For positive recorded current and voltage, the first-contact work
is nonincreasing with the cutoff, including when the first contact
jumps across a plateau or temporary recovery. Monotone bisection
encloses the boundary without assuming one smooth crossing. Report the
nominal enclosure, a threshold guaranteed under the adjacent-sample
model with independent ±25 mV cutoff displacements and a threshold
above which the target is ruled out even by the most favorable envelope.
The denominator uses the same retained 2.0 V contact bracket as the
parent. Prediction beyond the four records and practical cutoff selection
require separate evidence.

Run `python3.12 -B floor.py seal`, then
`capture --freeze-sha256 PIN` once. This output can be verified with
`audit --freeze-sha256 PIN --study-sha256 HASH`.
