# Can the Hakadi pulse response explain sustained voltage sag?

Two public Hakadi cell labels have paired 1C/2C static discharges and a
separate HPPC test. Extract ten nominal ten-second discharge pulses
from each test's recorded instruction and mode. Keep the author’s
voltage and current units and the raw source hashes. Use the means of
the final pre-pulse second, an early window around one second, and the
last recorded pulse second. Divide the rest-to-pulse voltage drop by
the measured change in discharge current.
[Published experiments](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130) ·
[Prior sustained-discharge comparison](../../docs/results/2026/11-28/hakadi-initial-charge-findings.md)

Count net extracted charge after the first pulse begins. Integrate
current by the trapezoidal rule in two arms. The second sets only the
mode-zero samples to zero current before integration. Both arms use
the original current readings for the pulse response ratios. Align the
two static charge origins to the pulse-test origin with either one
shared or two independent translations of up to ±50 mAh. The static
curves interpolate voltage and current linearly between integrated charge
knots. Interpolate the pulse response ratio linearly between pulse
anchors. No extrapolation enters the comparison.

At each registered charge anchor, subtract the product of the pulse
ratio and sustained current difference from the sustained voltage
difference. The pulse ratio is in ohms and the residual is in volts.
For fixed translations, the best uniform voltage offset is halfway
between the highest and lowest residual. The largest residual
magnitude after this correction is half their range.

Within a translation box, a shifted static ordinate of `V + R I`
is bounded exactly by its endpoints and all intervening sample knots.
Subtract the trace bounds to enclose each anchor residual. Half the
difference between the largest lower and smallest upper residual
bounds is a lower bound on the fit error. Common shifts may correlate
these enclosures. The lower bound remains valid across the whole box.
Bisect the lowest bound and retain exact point witnesses. The search
reports the surviving enclosure when the width or split limit is met.

```sh
python3.12 -B run_pulse.py seal
python3.12 -B run_pulse.py capture --freeze-sha256 FREEZE
python3.11 -B run_pulse.py replay --freeze-sha256 FREEZE --study-sha256 CAPTURE
python3.12 -B audit_pulse.py --freeze-sha256 FREEZE --study-sha256 CAPTURE
```
