# Cold energy retention transfers poorly at a 3.0 V cutoff

In the independent Warwick LG M50 campaign, applying a 1C cell's
cold-to-warm retention factor to a 2C cell overestimated energy at
**0 °C and 3.0 V in all 16 donor–target pairings** in cycle one.
The mean error was **0.722 Wh**. Its charge-reach term averaged
**0.707 Wh**, and its mean-voltage term averaged **0.015 Wh**. The
charge term had larger magnitude in every pairing. The result uses
four 1C and four 2C cells, with each cell's temperature comparison
paired to its own 25 °C discharge. [Warwick paper](https://doi.org/10.1016/j.electacta.2021.138524)

| Cold setpoint | Cutoff | First-cycle mean error (Wh) | First-cycle overestimates | Second-cycle mean error (Wh) |
| --- | ---: | ---: | ---: | ---: |
| 0 °C | 2.7 V | −0.274 | 0/16 | −0.348 |
| 0 °C | 3.0 V | +0.722 | 16/16 | +0.616 |
| 0 °C | 3.2 V | +0.520 | 16/16 | +0.436 |
| 10 °C | 2.7 V | −0.245 | 0/16 | −0.222 |
| 10 °C | 3.0 V | +0.323 | 16/16 | +0.391 |
| 10 °C | 3.2 V | +0.358 | 16/16 | +0.382 |

The second cycle has 12 available pairings because the 25 °C
repeat from cell 796 is absent. At 0 °C and 3.0 V, only three of
16 first-cycle pairings retain a positive error across independent
±25 mV threshold offsets. Allowing either available repeat in
each of the four roles leaves two uniformly positive pairings.
At 2.7 V the nominal sign reverses in every available pairing.
[Exact pair scores](../../../../successors/warwick-temperature-rate-v1.0.1/results/study.json)

The direction and charge-to-cutoff attribution at nominal 3.0 V
reproduce the pattern in the prior Stanford archive under a different
temperature and rate comparison. The difference between the 1C and 2C
groups in the Warwick study includes specimen and protocol effects.
The temperature comparison is paired within each cell. The rate
comparison uses distinct cells. These numbers support a cutoff-specific
comparison of these measured groups. Absolute state of charge, causal
rate effects and pack behavior remain unverified.
[Stanford findings](stanford-interaction-attribution-findings.md)

The first attempt rejected tied timestamps before any pair scoring.
Version 1.0.1 preserves all **657** tied rows in file order as
zero-duration intervals. Five ties change terminal voltage by at most
0.78 mV. The independent calculation integrates the original source
with Simpson's rule and checks the offset and repeat extrema.
[Recorded failure](../../../../successors/warwick-temperature-rate-v1/results/failure.json) · [Published archive](https://zenodo.org/records/4864437) · [Verification](warwick-temperature-rate-verification.json)
