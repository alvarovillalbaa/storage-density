# Usable LG M50 energy at the first voltage cutoff

Use the frozen first-sample donor coefficients from the
[temperature transfer study](../m50-temperature-transfer-v1/README.md).
Interpolate the measured 0.5 and 7.5 A anchors at 2.5 and 5 A on
each of the three cells. Compare the thermal correction with
zero coefficient at every cutoff from 3.0 to 3.2 V, while keeping
surface and surface-minus-chamber results. The corrected prediction
uses recorded query temperature. Its horizon uses the common charge
support of that temperature and the anchors. The measured reference
uses the query voltage over its recorded support.
[Published data](https://zenodo.org/records/4032561)

Stop each piecewise-linear curve at its own first contact with
the cutoff. Evaluate charge moved and terminal electrical work
in Ah and Wh from the first logged discharge sample. Retain exact
contacts at measured knots and cases that are censored by the end
of the supported curve.

New running voltage minima partition the cutoff band into open
intervals. Within each interval, a curve first reaches a cutoff
on a fixed decreasing segment. The stop charge is affine in
cutoff voltage. If the segment starts at voltage a and has
charge slope b with respect to voltage, the work from its start
to cutoff v is b × (v² − a²) / 2. Thus the signed energy error on
each paired interval is affine in squared cutoff voltage. Its
endpoint limits bound the error over the whole interval. Evaluate
breakpoints separately to retain first-contact behavior after a
voltage rebound.

Two absolute energy errors are equal where their signed error
sum or difference vanishes. Split each paired interval at those
exact squared-voltage roots. Enclose the width of each comparison
in volts using integer square roots at 10⁻¹² V resolution.
Widths in volts are descriptive shares of the chosen cutoff band.
The three specimens were exposed before this study. Measured
query temperature, fixed rate order, and support from recorded
traces make the result conditional. Independent thermal variation,
prospective stopping and pack validation remain open.

Run `python3.12 -B run_cutoff.py seal`, then `capture
--freeze-sha256 PIN` once. Verify with `replay --freeze-sha256 PIN
--study-sha256 HASH` and `audit_cutoff.py` with both pins.
