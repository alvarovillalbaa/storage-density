# An extracted-charge term fails to improve cutoff timing at nominal 2 A

An added nonnegative voltage drop proportional to charge removed raises the
best timely count at nominal 1 A from 25 to 29 of 277 observed 2.7 V
crossings in the monotone Rint model. Transferring the selected 1 A fit to the
nominal 2 A cells lowers the timely count from 14 to 8 of 72. Even when its
two coefficients are selected retrospectively on those 2 A records, the
exact maximum remains 16 of 72, the same as the scalar model.
[NASA Li-ion Battery Aging Datasets](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets) ·
[Previous scalar study](nasa-cutoff-gain-window-findings.md).

| Calibration and evaluation | Scalar drop gain | Gain and extracted-charge term |
| --- | ---: | ---: |
| Fit and score at nominal 1 A | 25 / 277 | 29 / 277 |
| Fit at nominal 1 A, score at nominal 2 A | 14 / 72 | 8 / 72 |
| Retrospective maximum at nominal 2 A | 16 / 72 | 16 / 72 |

A timely stop lies within 60 seconds of the observed first crossing.
At 1 A the selected throughput correction is about 0.029622 V/Ah, with
a gain of 2.282737 on the frozen drop. While the selected fit times four
additional stops within the margin, it misses 164 observed crossings on
the finite support, compared with 147 for the scalar fit. On transfer,
misses rise from 11 to 15. All fitted and transferred arms keep the
14 measured right-censored records free of predicted stops. The ledger
retains the 25 records that start at or below the cutoff separately.
[Record-level outcomes and exact coefficients](../../../../successors/nasa-cutoff-throughput-v1.1.0/results/study.json).

The two cohorts cover 388 discharges from eight cells at 4 °C. The
certificate sweeps every closed late boundary for the 349 observed
crossings. The audit decodes the source independently and checks 976
model-by-discharge first crossings. The original global arrangement run
was stopped during exact enumeration. The successor keeps the same
model, search domain and score, with a new tie rule for choosing a
representative when multiple coefficients attain the optimum.
[Boundary proof](../../../../successors/nasa-cutoff-throughput-v1.1.0/README.md) ·
[Original interruption](../../../../successors/nasa-cutoff-throughput-v1/results/arrangement-interruption.json) ·
[Verification](nasa-cutoff-throughput-verification.json).

The maximum bounds the stated two-coefficient family on the exposed
archived traces. The transfer result applies to the selected 1 A
representative. The simulations condition on measured current and initial
terminal voltage. Prospective accuracy at new loads and on new cells
remains unverified.
