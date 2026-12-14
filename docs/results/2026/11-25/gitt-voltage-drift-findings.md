# Loaded voltage decline in NMC811/graphite GITT

An added linear voltage decline during discharge makes a shared
diffusion slope compatible with **all 25 observations previously
excluded at 1 mV** despite allowing nonnegative memory from earlier
pulses. The fits use a single slope across each pulse and rest pair
and retain independent voltage offsets for the two branches. The
verified added declines span **0.977–5.812 mV over 20 s**. Per-case
necessary rates over all admissible clocks and histories correspond
to **0.162–4.518 mV over 20 s** if sustained at a constant rate.
[Model and proof](../../../../successors/gitt-voltage-drift-v1/README.md) ·
[Source cell measurements](https://data.mendeley.com/datasets/98thdkgp8z/1)

| Maximum voltage residual (mV) | Selected decisions | Decisions with finite fits | Necessary decline over 20 s (mV) | Verified finite decline over 20 s (mV) |
| ---: | ---: | ---: | ---: | ---: |
| 0.5 | 39 | 28 | 0.045–5.793 | 0.694–6.246 |
| 1 | 25 | 25 | 0.162–4.518 | 0.977–5.812 |
| 2 | 5 | 5 | 11.050–25.187 | 12.340–26.359 |
| 5 | 4 | 4 | 0.653–12.253 | 2.205–13.712 |

The ranges summarize the endpoints across different cases. Each
case belongs to the cohort at a budget only if it already had a
pulse–rest slope mismatch that survived every finite nonnegative
history amplitude at that budget. The 73 decisions cover 53
distinct pulse–rest pairs. Eleven decisions at 0.5 mV still lack
a finite fit at the registered sample-gap midpoints and history
settings. [Per-case bounds](../../../../successors/gitt-voltage-drift-v1/results/study.json) ·
[Exact grouped ranges](gitt-voltage-drift-analysis.json)

At 1 mV each finite upper witness lies 0.619–1.368 mV above its
universal lower bound when both are expressed over 20 s. At the
registered midpoint clocks, all 25 cases also fit when each earlier
pulse has the current pulse's relative amplitude. That history
raises the smallest certified decline found by 0.283–2.636 mV
compared with the zero-history option. At all four budgets, this
increase occurs in each of the 60 cases that fit under both
history settings. The bounds for all admissible histories remain
the per-case lower bound and the best verified finite witness.
[Earlier history analysis](../11-24/gitt-history-findings.md)

Independent parsing and directed arithmetic verified 219 supporting
pairs and every voltage point in the 122 finite witnesses, for
8,784 point checks. The frozen study and audit replayed byte for
byte on Python 3.11 and 3.12. The voltage records are from one
full cell. The extra term represents a compatible voltage trend
over the selected windows. Electrode-specific causes, equilibrium
voltage, physical diffusivity and pack-level implications remain open.
[Independent audit](../../../../successors/gitt-voltage-drift-v1/results/audit.json) ·
[Verification](gitt-voltage-drift-verification.json)
