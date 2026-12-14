# Which contribution dominates the sodium-ion cutoff loss?

Retain the [four paired Hakadi traces](../hakadi-sodium-voltage-window-v1/README.md)
and the original first-contact, adjacent-sample sensitivity.
Compare every nominal cutoff from 2.05 to 3.2 V. Each test uses
one discharge near 1.5 A and one near 3.0 A on the same specimen.
Use the inherited ±25 mV effective cutoff allowance either
independently on the two traces or as one shared offset.
[Source experiments](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

Let q₁ and q₂ be the extracted charges at cutoff. Let W₁(q) and
W₂(q) be cumulative terminal work. Write m = min(q₁,q₂).
The voltage contribution is W₁(m)−W₂(m). The charge-reach
contribution is the signed work after m. Define their difference
as F, positive when charge reach contributes more.

For q₁ ≥ q₂,

    F = W₁(q₁) + W₂(q₂) − 2 W₁(q₂).

For q₁ ≤ q₂,

    F = 2 W₂(q₁) − W₁(q₁) − W₂(q₂).

These formulas agree at equality. Because dW/dq is terminal
voltage, F increases with q₁ and decreases with q₂ if twice
the minimum voltage of each trace exceeds the maximum of the
other over the relevant portions. Check both strict inequalities
on the admitted prefixes. Piecewise-linear voltage in time and
strictly positive current extend them between samples.

The opposing corners of any admitted charge rectangle therefore
give exact extrema of F up to directed work-inversion intervals.
They also give the opposing extrema of total work loss. This
keeps the common charge inside both contributions. The independent
offset arm uses the inherited outer sample brackets for each trace.
The shared-offset arm takes the union of paired rectangles at all
common effective cutoffs in the allowed window. Each adjacent-sample
rectangle includes all charges between its recorded endpoint values.

Recorded voltages lie on 100 µV ticks. First-stop indices are
constant over each right-open tick interval, including its lower
endpoint. Hence the decisions cover the full continuous cutoff
domain, with the top endpoint evaluated separately. A strict positive
lower bound certifies charge-reach dominance. A strict negative upper
bound certifies voltage dominance. Opposite attained signs certify
that the ordering can change within the sensitivity model. Carry the
positive total-loss flag separately. Exact shared charge is located
by directed inversion under the inherited linear-in-time current
and voltage model.

Only extracted charge since the first selected sample is aligned.
The allowance moves the effective cutoff. It neither alters measured
voltage in the integral nor represents an instrument calibration.
Electrode mechanisms, initial-state sensitivity, controlled cold
performance, and cell-to-pack transfer remain open.
