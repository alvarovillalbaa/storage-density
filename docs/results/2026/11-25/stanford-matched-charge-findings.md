# Most energy loss at 3.0 V lies beyond the shared extracted charge

Cooling or increasing the discharge-rate label reduces delivered
energy in **70 of 72 paired condition changes** at 3.0 V. For every
one of those losses, the energy beyond the shared extracted-charge
interval exceeds the energy difference over that shared interval.
Averaged across all 72 comparisons, the charge-reach contribution
is **3.844 Wh** of the **4.146 Wh** signed mean loss, or 92.7%.
The comparison pairs the same specimens using the source label.
[Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Frozen method](../../../../successors/stanford-matched-charge-v1/README.md)

| Condition change at 3.0 V | Mean loss (Wh) | Mean charge-reach contribution (Wh) | Mean voltage contribution at shared charge (Wh) |
| --- | ---: | ---: | ---: |
| 25 °C to 5 °C at fixed rate label, 36 contrasts | 2.822 | 2.607 | 0.215 |
| 1C to 3C at fixed chamber setpoint, 36 contrasts | 5.471 | 5.082 | 0.390 |
| All contrasts | 4.146 | 3.844 | 0.302 |

With independent modeled cutoff offsets of ±10 and ±25 mV, the
same dominance is certified in **68 and 65 of 72** contrasts,
respectively. At a fixed 2.7 V, the voltage contribution on common charge
is larger in eight rate contrasts, four on LG and four on A123.
At 3.2 V the charge-reach contribution dominates all 62 positive
losses at zero offset. Immediate stops give an empty shared-charge
interval.
[Exact paired records and uncertainty enclosures](../../../../successors/stanford-matched-charge-v1/results/study.json)

Two A123 cooling comparisons at 3.0 V gain energy. In the larger
reversal, specimen 5 at labeled 3C reaches 3.0 V after about
4.55 s from the first warm sample and 767.25 s from the first
cold sample. Both tests apply approximately 7.50 A. The cold trace
delivers 4.910 Wh more through this cutoff. This reversal remains
under the ±25 mV sensitivity. The logged conditions leave the
cause unresolved.

The split describes where the energy differences accumulate in
these measured traces. Voltage changes can themselves make the
cutoff arrive sooner. The charge coordinate starts at the first
recorded discharge sample. Absolute state of charge, preparation,
test order, voltage metrology and lot variation remain separate
evidence needs.
[Experiment and specimen indexing](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/) ·
[Verification](stanford-matched-charge-verification.json)
