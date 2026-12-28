# Recharge start-time margin with one opening-charge correction

At **4.0600 V per cell**, the 83-string recharge admits independent start
errors of up to **±1.1 ms per trace**, at both tested requirements. The next
radius, ±1.2 ms, is excluded. Raising the cap to 4.0760 V increases the exact
0.1 ms grid maximum to ±1.8 ms at the stricter requirement and ±15.7 ms at the
looser requirement.

| Cap per cell (V) | Opening allowance (mAh) | Terminal requirement (W) | Attained radius per trace (ms) | First excluded radius (ms) | Witness terminal power lower bound (W) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4.0600 | 148 | 913.7335 | 1.1 | 1.2 | 922.4297 |
| 4.0600 | 150 | 912.7335 | 1.1 | 1.2 | 922.4297 |
| 4.0760 | 148 | 913.7335 | 1.8 | 1.9 | 922.4336 |
| 4.0760 | 150 | 912.7335 | 15.7 | 15.8 | 922.2671 |

The pair that attains ±15.7 ms uses about **148.752743 mAh** of opening-charge
correction and clears the full 1 W reserve. Its worst quarter-current mismatch
including the two sensor biases is about **99.93435 µA**. Its largest cell
voltage including static voltage bias is **4.06035 V**. The fixed correction
is valid for every pair of actual starts within the two shift intervals.

The search used 41 radius probes and closed all four grid maxima. The literal
audit reopened 99,571 trace samples and reconstructed the current, power, and
voltage enclosures from the same data. The numerical 0.1 ms grid is applied
to the piecewise-linear archive model. Actual clock behavior, the true initial
charge alignment, and synchronous series recharge remain open.

[Method](../../../../successors/hakadi-charge-2c-offset-jitter-v1/README.md) ·
[Frozen results](../../../../successors/hakadi-charge-2c-offset-jitter-v1/results/study.json) ·
[Verification](hakadi-charge-2c-offset-jitter-verification.json) ·
[Dispatch comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-offset-jitter-findings.md)
