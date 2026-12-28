# LG M50 terminal energy recovery falls across the recorded discharge currents

Across three LG M50 cells with a recorded full recharge, the ratio
of discharged Wh to subsequent recharge Wh fell from **95.45–95.51%**
at 0.5 A to **90.38–90.65%** at 5 A. Each cell's ratio declined in
both current steps, with the same ordering from the cycler counters.
The larger current coincides with a lower charge-weighted discharge
voltage. [Published Maccor logs](https://doi.org/10.5281/zenodo.4032561) ·
[Frozen analysis](../../../../successors/m50-energy-recovery-v1/README.md)

| Nominal discharge | Recovered / accepted energy | Discharged / returned charge | Recharge minus discharge (Wh) |
|---:|---:|---:|---:|
| 0.5 A | 95.45–95.51% | 99.62–99.69% | 0.860–0.871 |
| 2.5 A | 92.97–93.13% | 99.77–99.82% | 1.297–1.328 |
| 5 A | 90.38–90.65% | 99.80–99.89% | 1.765–1.818 |

The charge-weighted charge voltage stays between 3.816 and 3.826 V
across the nine sequences. The corresponding discharge voltage falls
from about 3.657 V at 0.5 A to 3.463–3.472 V at 5 A. The exact
factorization into charge and voltage ratios shows that the declining
voltage ratio drives the lower terminal energy recovery in these records.
Returned charge exceeds discharged charge by 0.0057–0.0190 Ah.

The pre-discharge and post-recharge readings after the two-hour top
rests differ by at most **0.7 mV** and **0.067 °C** in measured cell
temperature. Those observations characterize the recorded endpoints.
Stored-energy equality is unmeasured, so recharge Wh minus delivered
Wh includes any stored-energy drift as well as loss. The 7.5 A traces
end without recharge and retain their delivered energies of
16.622–16.702 Wh with missing return status.
[Exact cycle ledgers](../../../../successors/m50-energy-recovery-v1/results/study.json)

When each cell is held out in turn, using a mean for the matching
current lowers mean absolute error from 1.679 to 0.108 percentage
points across nine predictions. It improves eight predictions.
This assesses repeatability across the three cells in this campaign.
The tests use the same fixed current order in each cell, so
current, accumulated cycling and thermal history can covary.

The exact reconstruction covers 9,905 active intervals. Counter-based
ratios differ from integrated ratios by at most 0.0114 percentage
points. This comparison uses two reductions of the same recordings.
EN-03's 81% round-trip factor applies at the AC bus under its modeled
converter and storage assumptions. The cell-terminal measurements
isolate a different physical boundary. A pack comparison would
need converter and auxiliary losses and verified energy closure.
[EN-03 model](../../../../../energy-orchestration/successors/pv-matched-service-v1/README.md) ·
[Verification](m50-energy-recovery-verification.json)
