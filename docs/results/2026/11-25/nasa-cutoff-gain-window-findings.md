# A single voltage-drop gain can time at most 16 of 72 cold crossings

The timing objective on the nominal 1 A records selects a gain of
2.350645 for the monotone Rint model. It puts 25 of 277 measured
crossings within one minute at 1 A and **14 of 72** at nominal 2 A.
The earlier best fixed gain put **10 of 72** within one minute.
Both gains predict no crossing for the three 2 A records that end
above 2.7 V. The 14 timely crossings come from B0049 (eight),
B0050 (two) and B0051 (four).
[Protocol](../../../../successors/nasa-cutoff-gain-window-v1/protocol.json) ·
[Earlier fixed-gain comparison](nasa-cutoff-holdout-findings.md) ·
[NASA dataset](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

## Maximum timely counts

The columns use the same 72 observed first crossings at nominal 2 A.
The earlier-best and timing-fit columns use gains derived from
earlier data. The last three use the 2 A measurements retrospectively.

| Frozen shape | Earlier best | Nominal 1 A timing fit | Best common gain at 2 A | Best gains by cell at 2 A | Individually reachable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Monotone Rint | 10 | 14 | 16 | 20 | 66 |
| Monotone one-RC | 8 | 2 | 15 | 20 | 65 |
| Quadratic Rint | 3 | 3 | 14 | 22 | 72 |
| Quadratic one-RC | 4 | 6 | 16 | 22 | 72 |

The common-gain ceiling is **16 of 72**, including if the requirement
to avoid stops in measured right-censored records is lifted. At 1 A
it is **29 of 277** across the four shapes. All 72 windows admit an
individual gain with either quadratic shape. For the monotone shapes,
some modeled curves never make a new maximum drop during the event
window, so rescaling cannot put the first crossing there. The large
gap between individual and shared gains bounds what can be gained
from selecting a different constant.
[Exact intervals, gains and per-cell results](../../../../successors/nasa-cutoff-gain-window-v1/results/study.json)

## Evidence boundary

The two cohorts contain 388 discharges from eight NASA cells at
4 °C. All 25 initially low records and 14 right-censored records
stay in the study. Maximum counts apply to real nonnegative gains
on the already computed piecewise-linear voltage traces. They use
archived current, initial measured terminal voltage and finite
trace support. An independent first-attainment calculation and
direct gain partition enumeration both pass on 1,552 model-record
combinations, 1,283 nonempty timing intervals and 56 censor caps.
Python 3.11 and 3.12 produce byte-identical results.

The 2 A outcomes were previously exposed. Their retrospective
maxima bound the specified model family on this cohort. The
transferred gain uses only the 1 A outcomes for fitting. Current,
cell identity and aging histories vary together across the two
cohorts. Prospective timing and pack performance remain unverified.
[Independent audit](../../../../successors/nasa-cutoff-gain-window-v1/results/audit.json) ·
[Verification](nasa-cutoff-gain-window-verification.json)
