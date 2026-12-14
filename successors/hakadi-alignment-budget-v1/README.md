# Alignment budgets for a fixed Hakadi voltage fit

The preceding comparison used a fixed ±50 mAh shift budget. Invert that
comparison at 25 mV for the cell that exceeds the threshold. Compare
intervals centred on zero with intervals anchored to the tested −50 mAh
edge. The separable scalar search variable is the upper shift endpoint
in the anchored family and the halfwidth in the symmetric family.
Only shifts within the inherited ±50 mAh domain are admitted. The other
cell retains its full-range certificate in both pulse windows.

Each tested interval gets one affine background in nominal charge and,
in the pulse arm, one nonnegative gain. Use the same reconstructed
static and pulse data, charge range and interpolation as the preceding
study. Recenter the translated static charge at the middle of the
tested interval to reuse the symmetric-strip certificates. The pulse
resistance stays on the original nominal charge axis. For zero pulse
gain solve the exact affine minimax problem on the two admissible
nominal-charge endpoints at every absolute-charge knot.

The interval families are nested, so their optimal errors are
nondecreasing as their upper endpoints increase. An achieved error
at most 25 mV admits the entire interval. A certified minimum above
25 mV excludes it and every larger interval in that family. Use
bisection with directed fit bounds and retain every probe, including
an unresolved probe if the fit bounds straddle the threshold. Stop
once the endpoints differ by at most 0.05 mAh, the family is fully
admitted, the smallest domain is excluded, or a probe is unresolved.

The audit reconstructs the literal measurements, checks signed
contrasts for impossibility and continuous maximum errors for the
attaining fits, and replays search decisions from the proof values.
These are deterministic thresholds under the registered interpolation
on the archived cells. Absolute charge calibration, physical operating
limits and transfer to new cells need separate observations.
