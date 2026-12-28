# A donor correction improves withheld-current energy predictions

At 7.5 A and a 3.2 V cutoff, transferring a voltage correction from
the other two LG M50 cells lowered mean absolute delivered-energy
error from **0.821 to 0.029 Wh**. At 2.5 A the error fell from
**0.138 to 0.003 Wh**. The correction improved all six cell-current
cases at the primary cutoff, and all six at 3.0 V. Each prediction
used the evaluated cell's own 0.5 and 5 A curves. The evaluated cell's
query trace was outside training and prediction-horizon selection.
[Protocol](../../../../successors/m50-rate-transfer-v1/protocol.json) ·
[Chen et al. records](https://zenodo.org/records/4032561)

| Predictor | 2.5 A energy MAE to 3.2 V (Wh) | 7.5 A energy MAE to 3.2 V (Wh) | 2.5 A energy MAE to 3.0 V (Wh) | 7.5 A energy MAE to 3.0 V (Wh) |
| --- | ---: | ---: | ---: | ---: |
| Same cell, reuse 5 A | 1.361159 | 1.664335 | 0.738628 | 0.744584 |
| Same cell, voltage affine in current | 0.138089 | 0.821268 | 0.181723 | 0.319055 |
| Mean of the other two cells at query current | 0.024015 | 0.179967 | 0.018756 | 0.082527 |
| Same-cell affine model with transferred correction | 0.003283 | 0.029062 | 0.006540 | 0.017164 |

Each mean uses three paired cells. All 48 scored cutoff roles had an
observed and a predicted first crossing. At 7.5 A the uncorrected
affine curve predicted the 3.2 V cutoff 0.215–0.245 Ah early. The
premature cutoff accounts for 0.691–0.787 Wh of the 0.768–0.859 Wh
energy shortfall. The voltage difference on shared charge accounts for
the rest. The corrected prediction met both diagnostic tolerances of
0.25 Wh and 0.10 Ah in all three cells at 7.5 A. The uncorrected model
met both in zero cells and the direct donor mean in two. On common
charge support, the correction reduced mean profile error from 26.95
to 1.30 mV at 7.5 A and from 14.74 to 0.62 mV at 2.5 A.
[Per-cell results](../../../../successors/m50-rate-transfer-v1/results/study.json)

The comparison reuses three cells from one fixed-sequence campaign.
The local model interpolates between two tested currents at 2.5 A
and extrapolates beyond them at 7.5 A. The donor correction uses query
measurements at the same current and sequence position. Its apparent
transfer may include shared preparation and cycling history. Extracted
charge starts at the first logged discharge sample. The support and
integration rules address this archived data, with no inference about
absolute SOC or heat generation. Independent lots and a counterbalanced
rate sequence remain needed for a broader transfer claim.
[Verification](m50-rate-transfer-verification.json)
