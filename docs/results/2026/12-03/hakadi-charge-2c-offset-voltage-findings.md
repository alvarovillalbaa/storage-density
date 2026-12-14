# Recharge cap at 148 and 150 mAh of opening-charge allowance

For 83 Hakadi two-cell strings, **4.0600 V per cell** is the smallest
admissible cap on the 0.1 mV grid at both 148 and 150 mAh of opening-charge
allowance. This holds for the fixed 912.7335 W terminal target and the
913.7335 W target with reserve. Each case excludes **4.0599 V** over
continuous starts in both archived 10 s post-2C recharge phases.
[Exact archive bounds and witnesses](../../../../successors/hakadi-charge-2c-offset-voltage-v1/results/study.json)

| Opening allowance (mAh) | Power target (terminal W) | Last excluded cap (V per cell) | First attained cap (V per cell) |
|---:|---:|---:|---:|
| 148 | 912.7335 | 4.0599 | 4.0600 |
| 148 | 913.7335 | 4.0599 | 4.0600 |
| 150 | 912.7335 | 4.0599 | 4.0600 |
| 150 | 913.7335 | 4.0599 | 4.0600 |

The attaining pair is the same in all four cases. Its worst-corner cell
peaks are 3.8933500 and 4.0599881 V. The reconstructed pack terminal
power is 922.4281 W. It uses 147.6360 mAh of opening-charge difference.
The largest nominal quarter-current mismatch is 79.9606 µA, or
99.9606 µA with the two current-error allowances applied. Values are
rounded for display.

The archive search reused the high-cap witness and the low-cap exclusion
from the earlier power brackets. A voltage lower bound on each box of
window starts ruled out lower caps while preserving the original power,
quarter-current and opening-charge tests. The literal reconstruction
checked 99,571 samples, verified the attained voltage peaks, and closed
the same four adjacent grid brackets.
[Method](../../../../successors/hakadi-charge-2c-offset-voltage-v1/README.md) ·
[Verification](hakadi-charge-2c-offset-voltage-verification.json)

Evidence applies to the two power and charge reconstructions at nominal
channel timing. The 0.1 mV cap grid is the resolution of this calculation.
Synchronized series current, dynamic error and physical charge
acceptance on the dispatch stock trajectory remain unverified.
