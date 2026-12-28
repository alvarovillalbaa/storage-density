# Equal-charge windows change the terminal-work comparison

The three-hour 2016griafus run has a whole-branch output/input
work ratio of **100.492%**. Its logged discharge passes
**23.788 mAh**, while charging passes **23.373 mAh**. When
both branches use the same 23.373 mAh at the polarity reversal,
the input is **90.951 mWh** and the output is **90.093 mWh**,
giving **99.057%**. All 40 equal-charge windows in the study
give terminal-work ratios below 100%.
[Yuan and Stein archive](https://zenodo.org/records/17201475)

| Nominal cell type | Common charge (mAh) | 30-minute work ratio at full common charge | Three-hour work ratio at full common charge | Three-hour minus 30-minute (percentage points) |
| --- | ---: | ---: | ---: | ---: |
| 2032g | 69.499 | 98.646% | 98.740% | +0.094 |
| 2016griafus | 23.373 | 98.945% | 99.057% | +0.112 |
| 2430 | 59.615 | 98.585% | 98.653% | +0.068 |
| 1454 | 84.304 | 98.699% | 99.018% | +0.319 |
| 2032h | 66.606 | 98.634% | 98.793% | +0.159 |

The full-common-charge comparison favors the three-hour campaign on
all five types, with differences of 0.068–0.319 percentage points.
That ordering varies with depth. For type 2430, the three-hour run
has the smaller ratio on the first quarter, half and three quarters
of common charge. Type 2016griafus also changes ordering at one quarter.
On the longest matched window, type 1454 has mean terminal voltage gaps
of **50.15 mV** in the 30-minute run and **37.97 mV** in the three-hour
run.

The study sums the published work at every pulse end, including
shortened pulses, and interpolates cumulative work against passed
charge at each partial boundary. It excludes the initialization
discharge and rest intervals. The audit rebuilds all 400 pulse
totals and 78 nonzero cuts from the original rows. Its separate
voltage quadrature differs from the logged work by at most
**0.047 µWh per pulse** on the same capacity channel.

The figures use a terminal boundary and equal logged charge around
the polarity switch. Absolute state of charge, retained internal
energy, specimen identity and instrumental uncertainty remain open.
The two campaigns also differ in their histories. A causal
rest-duration effect or pack-level efficiency needs separate evidence.
[Frozen method](../../../../successors/yuan-gitt-terminal-work-v1/README.md) ·
[Exact results](../../../../successors/yuan-gitt-terminal-work-v1/results/study.json) ·
[Audit](../../../../successors/yuan-gitt-terminal-work-v1/results/audit.json) ·
[Verification](yuan-gitt-terminal-work-verification.json)
