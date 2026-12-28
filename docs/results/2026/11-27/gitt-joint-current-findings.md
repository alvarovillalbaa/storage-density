# Shared current trajectories resolve the GITT charge sensitivity

The flexible history model with local voltage-decline caps
requires about **213.874 mAh** of initial offset spread to fit
all 39 selected windows at its within-file slope variation
reference. The earlier necessary pairwise lower bound was
19.618 mAh, and the linearly interpolated current fit needed
219.611 mAh. Sharing one current path across all pulse starts
in each file accounts for most of the gap.
[Published NMC811/graphite measurements](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Previous pairwise and trapezoidal results](gitt-charge-offset-findings.md)

| Voltage-decline cap | History family | Minimum initial spread at reference (mAh) | Minimum rate multiple with spread ≤12.5 mAh |
| --- | --- | ---: | ---: |
| Removed | Zero | 0 | 0.989049 |
| Removed | Equal | 31.163293 | 2.599421 |
| Removed | Flexible ratio 0–2 | 0 | 0.989049 |
| Local | Zero | 213.874080 | 2.008869 |
| Local | Equal | 202.039988 | 2.488914 |
| Local | Flexible ratio 0–2 | 213.874080 | 2.008869 |

Each file uses one relative starting offset and one path
within the adjacent recorded current bounds. The shared
voltage slope is a function of the resulting discharged
charge. The reference in each row comes from the original
within-file slope fits. The table rounds the directed
enclosures. The exact values and the selected block mixing
fractions are retained in the study.
[Exact results and witnesses](../../../../successors/gitt-joint-current-v1/results/study.json)

The half-step decisions now resolve all five combinations
that the earlier intersample comparison left open at one,
two or four times the reference. The uncapped zero-history
model fits at its reference with zero initial spread. At
twice the reference, the three local-cap models and the
uncapped equal-history model all still require more than
12.5 mAh. All six combinations have feasible witnesses at
four times their reference.

The independent audit re-decodes 176,320 sampled current
rows. It checks the integrated increments between the
selected starts, the shared slope witness and the exclusion
of strictly better values for both directed slope bands.
The fitted current trajectories are permitted by the
declared endpoint bounds. Actual intersample current,
absolute starting charge, physical slope smoothness and
causal effects of rest duration remain unmeasured.
[Method](../../../../successors/gitt-joint-current-v1/README.md) ·
[Verification](gitt-joint-current-verification.json)
