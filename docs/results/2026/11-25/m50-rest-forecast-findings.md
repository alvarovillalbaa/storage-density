# Predicting two-hour LG M50 voltage from ten minutes of rest

With ten minutes of observed rest, adding the mean voltage increment
from the other LG M50 cells at the same preceding discharge current
gives **2.758 mV mean absolute error at two hours**. Eleven of the
twelve held-out predictions fall within the authored 5 mV diagnostic.
The largest miss is 5.7 mV on cell 03 after a 2.5 A discharge. The
analysis uses three complete cell holdouts from one laboratory
campaign, with four preceding discharge currents per cell.
[Frozen method](../../../../successors/m50-rest-forecast-v1/README.md) ·
[Published cycler logs](https://doi.org/10.5281/zenodo.4032561)

| Method | 30 min MAE (mV) | 60 min MAE (mV) | 120 min MAE (mV) | Within 5 mV at 120 min |
| --- | ---: | ---: | ---: | ---: |
| Persistence | 44.226 | 70.280 | 97.617 | 0/12 |
| Pooled donor increment | 11.246 | 17.076 | 26.408 | 0/12 |
| Same-current donor increment | 1.509 | 2.166 | 2.758 | 11/12 |
| Exponential fitted on prefix | 35.093 | 61.089 | 88.425 | 0/12 |
| Inverse-root tail fitted on prefix | 16.394 | 30.733 | 49.577 | 0/12 |
| Exponential, donor-calibrated time scale | 31.335 | 28.189 | 10.314 | 3/12 |
| Inverse-root tail, donor-calibrated time scale | 4.021 | 4.984 | 13.524 | 4/12 |

The first six observations are selected using only recorded values
available by each scheduled time. The last observation used as a
forecast anchor is 572–599 s into the rest. The donor-calibrated
shapes select 900 s for the exponential and 240 s for the inverse
root in each fold. The donor-calibrated inverse-root fit has an MAE
under 5 mV at both 30 and 60 minutes and a worst error of 37.49 mV
at two hours. The two-hour same-current MAE ranges from 2.350 to
3.488 mV by held-out cell. Full results retain every signed error
and the temperature observations.
[Per-cell and per-current results](../../../../successors/m50-rest-forecast-v1/results/study.json)

Across the twelve rests, voltages rise by **17.35–46.79 mV** from
60 to 120 minutes. The two-hour observations describe finite-time
relaxation at zero recorded current. Current order, depth of
discharge at the cutoff and thermal history can all affect the
measured recovery. The tested shapes and low within-campaign
errors leave equilibrium OCV, state of charge and stored-energy
closure unresolved. At 7.5 A the three rest traces reach two hours,
and the subsequent recharge is unobserved. Generalization needs
independent cells or laboratories, separated thermal and rate
effects, and longer equilibrium observations.
[Original parameterization experiment](https://doi.org/10.1149/1945-7111/ab9050) ·
[Terminal energy recovery study](m50-energy-recovery-findings.md) ·
[Verification](m50-rest-forecast-verification.json)
