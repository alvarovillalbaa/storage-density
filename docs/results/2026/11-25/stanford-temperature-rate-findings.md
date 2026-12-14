# Cold, high-rate energy falls below multiplicative predictions

At 3.0 V, multiplying separate cold and high-rate energy retention
factors overestimates delivered energy in **17 of 18** cold, high-rate
tests. The overestimate persists for **16 of 18** when each effective
cutoff can vary independently by ±25 mV. One of the remaining residuals
is positive and one spans zero. The fourth trace at 5 °C and labeled 3C
is reserved for scoring within each cell.
[Frozen protocol](../../../../successors/stanford-temperature-rate-v1/protocol.json) ·
[Stanford data](https://doi.org/10.17632/kxsbr4x3j2.2)

| Cell model, energy to 3.0 V | Matched cells | Additive energy MAE (Wh) | Multiplicative energy MAE (Wh) | Added voltage changes MAE (Wh) |
| --- | ---: | ---: | ---: | ---: |
| LFP, A123 ANR26650m1-B | 6 | 1.945 | 1.974 | 1.168 |
| NCA, Panasonic NCR18650B | 6 | 0.522 | 1.876 | 1.218 |
| NMC, LG INR21700-M50 | 6 | 1.956 | 3.195 | 2.057 |
| All | 18 | 1.474 | 2.349 | 1.481 |

Adding voltage changes at matched extracted charge has almost the
same pooled error as clipping the additive energy estimate at zero.
The model-by-model comparison changes that ranking. For **15 of 18**
cells, the larger absolute contribution to the voltage-curve energy
error comes from different charge delivered before the cutoff. The
smaller term is the difference in work on the shared charge interval.
The terms can offset each other. Three unclipped additive energy
predictions are negative at 3.0 V, so their scored values are zero.
[Per-cell energies and signs](../../../../successors/stanford-temperature-rate-v1/results/study.json)

At 2.7 V, the voltage-curve method has the lowest pooled MAE of
1.986 Wh, compared with 2.168 Wh for additive energy. At 3.2 V one
reference curve begins at or below cutoff, which leaves the
multiplicative prediction undefined. On the other 17 cells, additive
energy and the voltage curve give 0.841 and 0.902 Wh of pooled MAE.
The measured energies obtained from charge-linear chords differ from
the earlier time-linear interpolation by at most 0.000000138 Wh at
the three nominal cutoffs.
[Verification](stanford-temperature-rate-verification.json)

These are paired results for three commercial models and one
published test matrix. Rate labels and chamber temperatures specify
the comparison, and the integration uses recorded current. The
retrospective interaction includes the effects of test history and
operating conditions. Transfer to new cells, causal attribution and
installed pack behavior remain unevaluated.
[Experimental method](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/)
