# Starting-charge alignment changes the pooled LG M50 result

Across twelve full discharges of three Warwick LG M50 cells, the joint
60 s and 180 s finite-rest fit requires **±18.45 mV** when every trace
starts at the same charge coordinate. Allowing a relative starting
spread of up to **25.790063 mAh**, inherited from the NMC GITT study,
reduces the exact minimum to **±1.05 mV**. Both fits use the same
64 mV/mAh droop cap as the GITT study. The previous **±9.45 mV**
allowance therefore passes on the pooled records with that starting
spread and fails with a common origin.
[Warwick source logs](https://zenodo.org/records/4032561) ·
[NMC threshold study](gitt-rest-voltage-threshold-findings.md)

| Four-rate cohort | Minimum with common origin | Minimum with GITT starting-span cap |
| --- | ---: | ---: |
| LG M50 cell 02 | 2.20 mV | 0.00 mV |
| LG M50 cell 03 | 5.80 mV | 1.05 mV |
| LG M50 cell 04 | 1.35 mV | 0.00 mV |
| All three cells | 18.45 mV | 1.05 mV |

All entries are voltage halfwidths for the finite model. At the pooled
1.05 mV threshold the smallest attainable starting spread is
**10.53473 mAh**. The weak-order relaxation alone would permit a zero
voltage allowance with the inherited cap. The finite model still needs
1.05 mV because the 2.5 A and 5 A observations on cell 03 require
opposite charge orders at the two delays until their narrower voltage
bands touch. [Exact enclosures and fits](../../../../successors/m50-rest-alignment-v1/results/study.json)

At the nominal 180 s landmark, cell 03 after its 7.5 A discharge reads
2918.6 mV, while cell 04 after its 2.5 A discharge reads 2881.7 mV.
Cell 03 has discharged at least 3.48974 mAh more relative to the first
active sample. A common starting charge makes those two orderings
incompatible until the 36.9 mV separation is covered by the two
voltage bands. The 180 s observations were actually logged at about
206.62 and 199.01 seconds. The test uses the first eligible observed
sample for each delay and retains its exact timestamp.
[Frozen intake and model](../../../../successors/m50-rest-alignment-v1/README.md)

The Warwick records provide a different campaign and distinct cells.
The curves were refitted after full discharges, with one rest per
discharge, while the original GITT curves used repeated pulses in one
cell. The fitted offset spread quantifies compatibility under those
assumptions. Actual initial SOC, voltage uncertainty and transfer
under a matched GITT protocol need separate evidence.
[Verification](m50-rest-alignment-verification.json)

The matched-protocol search found publisher files for a 35 °C GITT
comparison on the separately labeled LFP cells YX07 and YX08 and a
Zenodo archive pairing five commercial cell types across 30-minute and
three-hour rests. The bounded file requests stopped at DNS resolution.
Public file listings and methods were inspected. Numeric originals from
these two campaigns were unavailable for this comparison.
[Che and Xu source listing](https://github.com/LeXuSECL/ML_SOC_Estimation_ACS_Energy_Letters/tree/main/Raw_data/2_GITT_test) ·
[Yuan and Stein archive listing](https://zenodo.org/records/17201475/preview/varied_cell_types.zip?include_deleted=0)
