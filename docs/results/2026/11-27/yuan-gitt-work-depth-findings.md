# The GITT work comparison changes with charge depth

Across all ten archived runs, charging requires more terminal work than
discharging returns at every positive matched depth from the recorded
polarity reversal. The mean difference is between **9.928 and 54.485 mV**
over the common supports. Dividing work by passed charge puts different
depths on the same voltage scale.
[Yuan and Stein archive](https://zenodo.org/records/17201475) ·
[Four-window study](yuan-gitt-terminal-work-findings.md)

The three-hour run has a smaller work deficit at full common depth
for each type. The ordering reverses at some smaller depth in all five
types. For type 2430, the three-hour run has the smaller deficit across
only **3.505%** of the charge-depth interval.

| Type | Common support (mAh) | Short minus long mean gap range (mV) | Gap at full support (mV) | Depth interval favoring three hours (%) | Full-depth bias limit per branch (mV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2032g | 69.499 | −8.113 to +3.569 | +3.569 | 95.623 | 0.892 |
| 2016griafus | 23.373 | −1.535 to +4.388 | +4.388 | 76.860 | 1.097 |
| 2430 | 59.615 | −7.428 to +2.529 | +2.529 | 3.505 | 0.632 |
| 1454 | 84.304 | −1.704 to +12.176 | +12.176 | 99.544 | 3.044 |
| 2032h | 66.606 | −3.043 to +6.220 | +6.220 | 87.218 | 1.555 |

With independent fixed offsets of **±5 mV** per work branch, neither
campaign has a guaranteed smaller deficit at any common depth for any
type. Four branch offsets can shift the difference by as much as
20 mV. At full depth, an offset bound below the last column guarantees
the nominal ordering. Equality permits a tie. Within a single run, two
branch offsets can shift the mean gap by 10 mV. Nine of ten runs keep a
positive deficit at every depth even under that sensitivity. The
30-minute 2016griafus run keeps it over 99.99845% of its common interval.

The calculation merges **1,381,149** depth knots from the four work
branches per type. It checks the same **1,411,624** recorded pulse
samples and reconciles all 40 registered windows from the earlier study.
Each depth fraction measures length along the charge axis. The bounds
use linear work interpolation in logged capacity and include the
right-hand limit at zero.

The offsets are a sensitivity assumption on logged terminal work.
The archive leaves instrument error, comparable state of charge,
irreversible heat and the causal effect of rest duration unresolved.
[Frozen method](../../../../successors/yuan-gitt-work-depth-v1/README.md) ·
[Exact results](../../../../successors/yuan-gitt-work-depth-v1/results/study.json) ·
[Verification](yuan-gitt-work-depth-verification.json)
