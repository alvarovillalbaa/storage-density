# Retiming two archived charge windows under common clock error

With 83 two-cell strings, 149 mAh opening allowance and the full 1 W
terminal reserve, a retimed pair supports **±16.41 ms** with entirely
common clock error. The nominal-start cover excludes **±16.42 ms**
at the same requirements. The witness works at the lower cap of
4.06035 V per cell and the exclusion holds at the upper cap of
4.0760 V. This gives the same bracket throughout that voltage interval.
The attained radius is 4.21% above the previous fixed pair's 15.7471 ms.

| Common fraction | Attained radius (ms) | All-start exclusion (ms) |
|---:|---:|---:|
| 25% | 15.74 on the registered grid | 15.81 by direct search |
| 50% | 15.75 | 15.76 |
| 75% | 15.95 | 15.96 |
| 100% | 16.41 | 16.42 |

The direct 25% search retains unresolved boxes. The inherited fixed
pair gives a finer lower bound of 15.7471 ms. The exclusion at 50%
gives an upper bound of 15.76 ms at 25%, since the 25% timing set
contains the 50% timing set at the same radius.

The first capture reached its subdivision limit in the 25% arm and
excluded 15.86 ms. It remains archived. Version 1.1 uses exact violating
timing shifts from candidate centers and records unresolved boxes at a
registered minimum width. Its replay and literal audit reproduce both
voltage endpoints, all eight cases and six adjacent brackets from
99,571 samples. The result remains conditional on archive interpolation
and modeled requirements. A synchronized-pack experiment and the
separate TalTech consumer transfer remain pending.

[Method](../../../../successors/hakadi-charge-2c-retimed-clock-v1.1/README.md) ·
[First capture](../../../../successors/hakadi-charge-2c-retimed-clock-v1/results/study.json) ·
[Version 1.1 result](../../../../successors/hakadi-charge-2c-retimed-clock-v1.1/results/study.json) ·
[Verification](hakadi-charge-2c-retimed-clock-verification.json)
