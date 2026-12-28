# Voltage-to-current timing margin after 2C discharge

The **83-string** Hakadi witness retains its **±25.8 ms
start-error radius per trace** with an additional **±20 ms
of voltage-to-current offset** on either trace. The certified
cap interval is **4.03545 to 4.0760 V per cell**. The reserve
lower bound is **2.6341 W**, rounded down. Comparing the
worst-case power enclosures bounds the modeled power loss
from this lag to **2.32–5.05 mW**, rounded outward.
Hakadi's instrument notes report
an approximate 20 ms delay between its current and voltage
measurements, motivating the symmetric sensitivity case.
[Instrument notes](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#measurement-equipment) ·
[Inherited start-time result](hakadi-charge-2c-jitter-findings.md)

| Voltage-to-current lag radius (ms) | Exact witness peak including voltage bias (V) | Pack terminal reserve lower bound (W), rounded down |
|---:|---:|---:|
| 0 | 4.03545 | 2.6389 |
| 20 | 4.03545 | 2.6341 |
| 40 | 4.03545 | 2.6297 |
| 100 | 4.03545 | 2.6189 |
| 250 | 4.03545 | 2.5994 |
| 500 | 4.03565 | 2.5675 |

With the largest lag radius tested, the pinned pair still
attains 25.8 ms at caps from **4.03565 to 4.0760 V per
cell**. Its voltage peak rises by **0.20 mV**. These six
cases use the same nominal current-window starts. The power
lower bound integrates the pointwise minimum voltage over
the allowed time offsets, which also covers bounded
time-varying voltage shifts. Sampled constant-lag combinations
supply the upper end of each minimum-power enclosure.

The four quarter-current tests retain their inherited
bias-adjusted worst difference of about 99.984 µA. The
global 25.9 ms exclusion at 4.0760 V carries over to every
listed lag case because every uncertainty set includes
zero lag. The prior 82-string exclusion also carries over.
The numerical certificates leave actual channel-delay
calibration and synchronized pack recharge open.
[Exact lag results](../../../../successors/hakadi-charge-2c-channel-lag-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-channel-lag-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-channel-lag-verification.json) ·
[EN-03 application](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-channel-lag-sizing.md)
