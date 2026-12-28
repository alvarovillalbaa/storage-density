# Hakadi start-time margin after 2C discharge

The largest qualifying radius on the **0.1 ms grid is
±25.8 ms per trace** at 83 strings across the continuous
cap interval **4.03545–4.0760 V per cell**. At 4.0400 V the
84-string case reaches the same radius. Each trace follows
a 2C discharge. All four corresponding quarters satisfy
the 100 µA current difference limit with the inherited
measurement biases and 1 W terminal reserve.
[Fixed-start count certificates](hakadi-charge-2c-count-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Tested cap per cell (V) | Attained radius per trace (ms) | First excluded radius (ms) | Witness reserve lower bound (W), rounded down |
|---:|---:|---:|---:|---:|
| 83 | 4.03655 | 25.8 | 25.9 | 2.638 |
| 83 | 4.0400 | 25.8 | 25.9 | 2.638 |
| 83 | 4.0760 | 25.8 | 25.9 | 2.638 |
| 84 | 4.0400 | 25.8 | 25.9 | 13.667 |

All four cases use the same attaining pair. Its worst
bias-adjusted voltage across all allowed shifts is
**4.03545 V**, so the witness also works at that cap.
The exclusion of 25.9 ms at 4.0760 V for 83 strings holds at
every tighter cap. Together these certificates extend the
established 83-string band down by **1.10 mV per cell**.
The prior exclusion of 82 strings with fixed starts at
4.0760 V still applies throughout that band.

The reserve on the common witness rises by 11.028 W when
one string is added, rounded down. The first excluded
radius at 4.0400 V stays at 25.9 ms. At the attained radius
the two independent errors can differ by up to 51.6 ms.

The solver closed 48 radius probes using 946 start-pair
subdivisions. The archived signals are interpolated between
observations. The radii describe constant start errors that
move current and voltage together within a trace. Measuring
channel delays, clock drift and simultaneous recharge in
a connected pack remains separate empirical work.
[Exact radius brackets and witnesses](../../../../successors/hakadi-charge-2c-jitter-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-jitter-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-jitter-verification.json) ·
[EN-03 sizing application](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-jitter-sizing.md)
