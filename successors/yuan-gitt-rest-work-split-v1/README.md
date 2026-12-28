# Finite-rest voltage references in matched-charge GITT work

Keep the [matched work windows](../yuan-gitt-terminal-work-v1/README.md)
and the [ten campaign voltage ledgers](../yuan-gitt-campaign-transfer-v1/README.md)
from the [Yuan and Stein archive](https://zenodo.org/records/17201475).
From the recorded polarity reversal, use the last equal charge of
charging and the first equal charge of discharging.

Assign each pulse the voltage measured after its own rest landmark.
Multiply that voltage by the portion of the pulse's logged charge
included in the window and sum across pulses. This is a right-endpoint
reference integral in recorded charge. First use 30 minutes in both
campaigns. Then use the last observation of each scheduled rest,
30 minutes in the short run and 180 minutes in the long run.

At each registered quarter, half, three-quarter and full depth,
split the terminal work gap into the charge-minus-discharge reference
and the remaining terminal-minus-reference term. Normalize by the
same passed charge to express the terms in millivolts. Repeat for
the short-minus-long comparison. Changing the reference moves equal
and opposite amounts between the two components. It leaves the
terminal work unchanged.

For the reference alone, merge the boundaries of all four pulse
sequences on the common depth axis. Integrated work is affine inside
each interval. After division by depth the extrema are at the interval
ends or at the right limit at zero. Exact zeros partition positive and
negative depth lengths. This continuous claim covers the finite-rest
reference and its sensitivity to timing. The terminal decomposition
uses the four registered depths.

The finite-rest anchor represents a measured voltage at a particular
time after a pulse. The remainder includes within-pulse equilibrium
voltage changes as well as loaded and relaxation effects. Neither
term identifies heat, equilibrium hysteresis, common state of charge
or the causal effect of changing the rest schedule.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_split.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_split.py --freeze-sha256 <pin> --study-sha256 <pin>
```
