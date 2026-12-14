# First qualifying Hakadi moving-average duration

The shortest qualifying moving means on the 100 ms grid
are **9.7 s, 9.5 s and 8.9 s** for the selected 80-, 81-
and 82-string configurations. Every placement of that mean
within its ten-second window meets the 100 µA current
difference limit for the attaining pair. The caps, fixed
quarter condition and 1 W terminal reserve carry forward.
[Moving gap results](hakadi-charge-rolling-gap-findings.md) ·
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Parallel two-cell strings | Cap per cell (V) | First qualifying duration (s) | Worst moving gap in its witness (µA), rounded |
|---:|---:|---:|---:|
| 80 | 4.0760 | 9.7 | 83.50 |
| 81 | 4.0400 | 9.5 | 81.50 |
| 82 | 4.0400 | 8.9 | 99.56 |

Each shorter grid duration is excluded. Each longer grid
duration through 10 s also has a witness. This pattern
comes from the grid decisions, with no assumed ordering
of feasibility by duration. At the common 4.0400 V cap,
an 82nd string lowers the first qualifying duration by
0.6 s. The corresponding 8.9 s average still covers 89%
of the ten-second record.

The three cases contain 300 grid decisions. The search
reuses six earlier exclusions and derives 133 more by
exact integer partition. A qualifying shorter mean would
also qualify any window made of an integer number of those
means. The remaining 161 decisions use exact power and
current bounds with 578 subdivisions. There are 22
attaining grid points and 278 exclusions.
[Exact grid and witnesses](../../../../successors/hakadi-charge-rolling-span-v1/results/study.json) ·
[Verification](hakadi-charge-rolling-span-verification.json)

The ±10 µA independent current bias and ±50 µV voltage
bias are inherited. The cutoff is on averaging duration
in the model. Instrument bandwidth and synchronized
recharge in a connected pack remain open.
[EN-03 duration screen](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-rolling-span-sizing.md)
