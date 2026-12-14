# Cold and high-rate energy overestimation persists through 3.029 V

Under independent ±25 mV cutoff offsets, the same **16 of 18 Stanford
cells** overestimate delivered cold and high-rate energy throughout
**2.700–3.029 V**. Beyond that certified interval the count falls. The
registered test across 2.900–3.100 V reaches a minimum of **14**, so the
criterion of at least 16 throughout that band fails. Every NCA cell and
every NMC cell keeps the positive error across the full 2.700–3.200 V
study domain. The changing counts come from the six LFP cells.
[Stanford archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Frozen protocol](../../../../successors/stanford-interaction-map-v1/protocol.json)

| Cutoff assumption | Continuous certified interval containing 3.000 V with at least 16 overestimates | Minimum in 2.900–3.100 V |
| --- | --- | ---: |
| Nominal | 2.700–3.116 V | 16 |
| One common offset within a cell | 2.700–3.091 V | 15 |
| One common offset across all cells | 2.700–3.091 V | 15 |
| Four independent offsets within each cell | 2.700–3.029 V | 14 |

An offset shared across the four conditions of each cell extends the
certified 16-cell interval by 62 mV relative to independent offsets.
The same 16 identities need not persist under that assumption. Exactly
15 cells cover the entire shared-offset interval individually, with one
LFP cell entering before another leaves. A single offset shared across
all 72 discharges gives the same certified count in this archive. These
are lower bounds across closed 1 mV bins. A change in the count reports
where a certificate stops and leaves any exact crossover voltage open.
[Complete cell and cohort sign atlas](../../../../successors/stanford-interaction-map-v1/results/study.json)

## Cell-level differences

LFP cell 5 underestimates delivered energy throughout the full domain
under every tested offset scenario. LFP cell 2 nominally underestimates
through 2.930 V and overestimates from 2.935 V. Independent offsets
allow both signs at every cutoff from 2.700 through 3.095 V for that
cell. Some offsets make the LFP cell 6 ratio undefined in bins starting
at 3.053 V because its 25 °C, labeled 1C reference begins at
3.078298 V and can stop with zero extracted charge. A zero-energy
combined target with a positive reference remains a scored prediction.

The study reproduces the accepted nominal overestimate counts of 16,
17 and 14 at 2.700, 3.000 and 3.200 V. Under independent offsets the
three exact-point counts are 16, 16 and 13. The same certified sign
operation in the [Warwick comparison](warwick-cutoff-map-findings.md)
found no bin where all donor–target pairs shared a sign under independent
offsets. Stanford pairs cold and rate conditions within cells. Warwick
transfers retention between different rate cohorts. Their cutoff maps
describe those respective tests.

The independent audit rebuilds charge and work at every threshold from
the retained source projection. Results use the original specimens,
charge-linear interpolation, nominal labeled rates and modeled offsets.
Actual calibration correlation, new batches, causal electrochemical
effects and pack-level transfer remain to be measured.
[Verification](stanford-interaction-map-verification.json)
