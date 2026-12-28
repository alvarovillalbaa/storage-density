# Disagreement after charge and voltage alignment in GITT

A common charge displacement and a constant voltage offset bring
both branches within 10 mV for three of the five cell-type pairs.
Type 2016griafus needs **11.24 mV** under the shared model and
**7.43 mV or less** when each branch can use its own offsets.
Type 1454 still needs **15.96 mV on charge** and **10.50 mV on
discharge** with the separate offsets. These are maximum absolute
errors across the retained observations for each fit.
[Yuan and Stein benchmark](https://zenodo.org/records/17201475)

| Type | Shared charge, zero bias (mV) | Shared charge and bias (mV) | Separate charge branch (mV) | Separate discharge branch (mV) |
| --- | ---: | ---: | ---: | ---: |
| 2032g | 3.17 | 2.61 | 2.28 | 2.61 |
| 2016griafus | 16.61 | 11.24 | 7.43 | 3.67 |
| 2430 | 5.98 | 3.76 | 3.69 | 3.48 |
| 1454 | 19.55 | 16.06 | 15.96 | 10.50 |
| 2032h | 13.99 | 8.97 | 3.99 | 3.84 |

The calculation uses the same 168 interior 30-minute knots as the
earlier study. A shared displacement increases the long-run charge
query and decreases its discharge query by the same amount. It is
bounded by the smaller of the two branch shift limits. A shared
voltage offset is subtracted from all the short-minus-long
residuals. The separate fit gives each branch its own shift and
bias and restores its original shift allowance. The 2016griafus
improvement therefore applies to that joint relaxation of the model.
[Earlier campaign study](yuan-gitt-campaign-transfer-findings.md)

The best shared type-1454 fit uses a charge displacement of about
−1.2954 mAh and subtracts a bias of about −4.8632 mV. Exact
fraction comparisons locate each optimum across the whole
permitted shift interval. The audit independently verifies each
attaining fit and excludes strict improvement between every pair
of charge-knot crossings.
[Frozen method](../../../../successors/yuan-gitt-voltage-bias-v1/README.md) ·
[Exact results](../../../../successors/yuan-gitt-voltage-bias-v1/results/study.json) ·
[Audit](../../../../successors/yuan-gitt-voltage-bias-v1/results/audit.json)

The bound applies to archived knots and the declared interpolation.
The fitted offsets do not identify actual instrument bias or
absolute state of charge. Specimen identity, test history and
causal effects of rest duration remain unresolved.
[Verification](yuan-gitt-voltage-bias-verification.json)
