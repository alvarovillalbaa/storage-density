# Common charge alignment with current and transition uncertainty

The complete post-2C archive screen **excludes every finite
string count at caps through 4.0760 V per cell**, even when
the net charge coordinates include the earlier current and
stage-transition sensitivities. The calculation tests
whether any admissible realization of those uncertainties
gives equal accumulated charge from the two recorded
discharge starts and also meets the fixed-quarter current
limit.
[Complete nominal screen](hakadi-charge-2c-aligned-count-findings.md) ·
[Cycle-origin sensitivity](hakadi-charge-2c-cycle-origin-findings.md) ·
[Hakadi static-test records](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#static-capacity-tests)

| Complete cover at 4.0760 V per cell | Nominal charge coordinates | Widened charge coordinates |
|---|---:|---:|
| Overlapping start-interval pairs | 138,298 | 3,493,776 |
| Pairs surviving the 10 s mean-current bound | 9 | 282 |
| Pairs surviving all four quarter-current interval tests | 0 | 0 |

The wider prefix uses **±10 µA** static current bias per
trace and independently signed **±4 A** during the measured
step or mode crossings. From discharge start to the first
recharge sample, the allowed cell-2-minus-cell-1 shift is
**18.74 to 19.66 mAh**, rounded outward. The 100 µA
quarter-current limit retains its worst-static-corner
interpretation. The corresponding nominal allowance is
80 µA after allocating 20 µA to independent current offsets.

The initial cover already excludes all pairs before imposing
any minimum power or branching. At 4.0400 V the voltage
domain is contained in the tested 4.0760 V domain, so the
same exclusion applies. The proof uses fixed window starts,
nominal channel alignment, and the two recorded discharge
origins. An empirical alignment at another initial state or
along a connected series trajectory requires separate evidence.
[Exact wider-origin bounds](../../../../successors/hakadi-charge-2c-widened-alignment-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-widened-alignment-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-widened-alignment-verification.json) ·
[EN-03 interpretation](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-widened-alignment-sizing.md)
