# The finite-rest reference changes the GITT work attribution

For the same ten GITT runs, switching from a common 30-minute
voltage reference to the end of each campaign's scheduled rest
reverses the sign of the between-campaign residual in **15 of 20**
matched-depth comparisons. All 40 run-level gaps calculated from
logged terminal work remain unchanged. At full common depth the
reference change reallocates **6.708–9.780 mV** between the two
terms, exceeding the measured between-campaign contrast in four
of the five types.
[Yuan and Stein archive](https://zenodo.org/records/17201475) ·
[Exact decomposition](../../../../successors/yuan-gitt-rest-work-split-v1/results/study.json)

The table shows the 30-minute campaign minus the three-hour campaign
at full common depth. Each residual is the terminal contrast minus
the corresponding reference contrast.

| Cell type | Terminal contrast (mV) | Residual with both references at 30 min (mV) | Residual with native rest ends (mV) |
| --- | ---: | ---: | ---: |
| 2032g | +3.569 | +2.105 | −7.675 |
| 2016griafus | +4.388 | +5.276 | −3.991 |
| 2430 | +2.529 | +0.337 | −8.346 |
| 1454 | +12.176 | −0.102 | −6.810 |
| 2032h | +6.220 | +6.303 | −3.253 |

Across every positive matched depth, using the 180-minute sample
instead of the 30-minute sample reduces the long campaign's mean
charge-minus-discharge reference gap by **2.100–9.780 mV** across
the source cohort. At the shared 30-minute landmark, the reference
contrast between campaigns changes sign with depth in all five
types. Using native rest ends makes it positive at every depth in
2032g, 2016griafus and 2430, and on 93.68% and 98.91% of the
common supports for 1454 and 2032h respectively. These percentages
describe length on the recorded charge axis.

The independent audit reread 600 zero-current landmarks against
400 pulse ends. It recomputed the 377 continuous reference
intervals by summing pulse overlaps and verified all 40 work
closures against the prior terminal-work record. The isolated
replay reproduced the exact output.
[Independent audit](../../../../successors/yuan-gitt-rest-work-split-v1/results/audit.json) ·
[Verification](yuan-gitt-rest-work-split-verification.json)

The split is tied to a declared finite-rest measurement and an
endpoint integration convention. It does not measure irreversible
heat or establish a causal effect of the rest schedule.
[Registered method](../../../../successors/yuan-gitt-rest-work-split-v1/README.md)
