# Refined timing transition in the Hakadi recharge archives

With 83 strings, **±15.7471 ms per trace** is attainable and **±15.7472 ms**
is excluded. These adjacent radii apply throughout **149–150 mAh** of
opening-charge allowance, from base terminal power through the full 1 W
reserve and from **4.06035 to 4.0760 V per cell**. The resolution of this
modeled result is 0.0001 ms.

| Independent start-error radius (ms) | Last excluded allowance at 4.0760 V (mAh) | First attained allowance at 4.0760 V (mAh) |
| ---: | ---: | ---: |
| 15.7471 | 148.752 | 148.753 |
| 15.7472 | 152.380 | 152.381 |

The allowance brackets use a 0.001 mAh grid and hold at both power targets.
The attaining pair at 15.7471 ms uses a fixed correction of about
**148.752778 mAh** and supplies at least **922.2671 W** at the pack terminal.
Its worst bias-adjusted quarter-current difference is about **99.999934 µA**
against a 100 µA limit. Both shifted windows stay within the voltage cap
even at 4.06035 V. At 15.7472 ms the minimum allowance exceeds 150 mAh even
at the largest tested cap and the lower power requirement.

A literal check held the attaining nominal starts fixed and increased only
the radius to 15.7472 ms. Their voltage and reserve still qualify, and their
bias-adjusted quarter-current difference rises to about 100.000276 µA. The
fixed pair therefore loses eligibility at the current constraint. The
global exclusion also covers every other pair of starts within the cap.

The coarse 15.7–15.8 ms interval narrowed by a factor of 1,000. Ten
interior probes bracketed both requirement corners. Each probe covered
the continuous start domain, and the endpoints were checked on the finer
opening-allowance grid. The literal audit reopens 99,571 trace samples and
reproduces the corner certificates. The fine numerical resolution depends
on the trace interpolation and the inherited static sensor-error model.
Clock resolution, joint pack behavior and charge alignment still require
physical measurements.

[Method](../../../../successors/hakadi-charge-2c-jitter-transition-v1/README.md) ·
[Frozen results](../../../../successors/hakadi-charge-2c-jitter-transition-v1/results/study.json) ·
[Verification](hakadi-charge-2c-jitter-transition-verification.json) ·
[Dispatch comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-jitter-transition-findings.md)
