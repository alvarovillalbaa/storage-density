# Common timing error leaves the fixed Hakadi pair's current limit in place

The two archived post-2C recharge windows from the independent timing
study support a marginal start-error radius of **15.7471 ms** and fail at
**15.7472 ms** for every split between shared and independent timing error.
This holds across the modeled 4.06035–4.0760 V cell caps, with 83 two-cell
strings, a 149 mAh opening allowance and the full 1 W terminal reserve.

The smaller radius is already feasible over the square of independent
shifts. Every mixed timing set at that radius is inside the square. At the
larger radius, delaying both windows by 15.7472 ms gives a third-quarter
current difference of 100.000276 µA with the inherited static bias
allowance, above the 100 µA threshold. An equal shift belongs to every
mixed timing set. The attaining endpoint has a terminal-power lower
bound of 922.267143 W against a requirement of 913.733498 W.

The registered grid also closes all ten fixed-pair cases. The signed
opening corrections below are the minimum-magnitude values at 15.74 ms
and apply at both tested caps. The current condition excludes 15.75 ms
in every row.

| Shared fraction | Last attained (ms) | First excluded (ms) | Opening correction (mAh) |
|---:|---:|---:|---:|
| 0% | 15.74 | 15.75 | 148.752773 |
| 25% | 15.74 | 15.75 | 148.749718 |
| 50% | 15.74 | 15.75 | 148.746664 |
| 75% | 15.74 | 15.75 | 148.743608 |
| 100% | 15.74 | 15.75 | 148.740551 |

Moving from independent to entirely common error reduces the required
opening correction by 0.012221 mAh at the same marginal radius. This is
a change in the worst-case correction for the archive interpolation.
For alternative starts the independent residual still gives a necessary
bound. For shared fraction s < 1, any pair at radius at least
15.7472/(1−s) ms inherits the earlier all-start exclusion. The exact
15.7471–15.7472 ms bracket concerns the inherited pair. Physical timing
calibration and synchronized pack measurements remain open.

The 1.0.0 capture stopped before emitting a study because it called a
power method missing from the native integrator. Version 1.0.1 uses the
common method, and retains the first frozen attempt and failure.

[Method](../../../../successors/hakadi-charge-2c-shared-clock-v1.0.1/README.md) ·
[Frozen result](../../../../successors/hakadi-charge-2c-shared-clock-v1.0.1/results/study.json) ·
[Verification](hakadi-charge-2c-shared-clock-verification.json) ·
[Failure receipt](../../../../successors/hakadi-charge-2c-shared-clock-v1/results/failure.json)
