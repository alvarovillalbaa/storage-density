# EN-02 pulse and relaxation voltage with a shared diffusion slope

At a 1 mV maximum residual per sample, the isolated-pulse model is
excluded for **29 of 180** pulse and relaxation pairs in the 10–30 s
rest window and **63 of 180** in the 10–60 s window. Of these, **19 and
50** respectively have separate branch fits at the same midpoint switch
times. The separate fits establish that a good local shape on each
branch can coexist with incompatible slopes. All of those mismatches
persist within the subset with near-nominal current throughout the
active core and near-zero current in the evaluated rest window.
[Derivation](../../../../successors/gitt-shared-slope-v1/reference.md) ·
[Source dataset](https://data.mendeley.com/datasets/98thdkgp8z/1)

The same 10–30 s active window is used in both comparisons. Allowing
independent branch offsets absorbs a constant voltage shift at the
current change. Onset and interruption can move independently
through the observed sample gaps, while the selected samples stay
fixed. A whole-box exclusion therefore survives any admitted retiming.

| Rest window | Maximum residual | Shared slope for all timings | Shared slope witnessed at midpoint | Excluded at all timings | Unresolved | Excluded with separate midpoint fits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10–30 s | 0.1 mV | 0 | 0 | 180 | 0 | 0 |
| 10–30 s | 0.5 mV | 42 | 21 | 97 | 20 | 76 |
| 10–30 s | 1 mV | 120 | 13 | 29 | 18 | 19 |
| 10–30 s | 2 mV | 169 | 1 | 10 | 0 | 5 |
| 10–30 s | 5 mV | 174 | 0 | 6 | 0 | 3 |
| 10–60 s | 0.1 mV | 0 | 0 | 180 | 0 | 0 |
| 10–60 s | 0.5 mV | 25 | 21 | 111 | 23 | 67 |
| 10–60 s | 1 mV | 100 | 11 | 63 | 6 | 50 |
| 10–60 s | 2 mV | 159 | 7 | 11 | 3 | 6 |
| 10–60 s | 5 mV | 171 | 1 | 7 | 1 | 4 |

The midpoint column counts additional witnesses beyond the all-timing
certificates. The separate-fit column is a subset of exclusions. At
1 mV, extending the rest window lowers the number of shared-slope
witnesses from 133 to 111. The 29 short-window exclusions persist
and 34 more pairs are excluded. At 5 mV the four longer-window slope
mismatches all come from pulse 36, in the traces labelled 8, 10, 16
and 32 minutes. Their active slope is strictly more negative than
the relaxation slope, even after allowing both timing intervals.
The 50 longer-window mismatches at 1 mV divide equally between
the two directions, so these data support no common correction
direction across the cohort.

The ledger retains 176,320 source samples and 380 pair roles across
190 pulses. Ten roles lack an onset bracket and ten have an
unavailable active window. The other 360 yield 1,800 assessments
over five authored residual budgets. The independent audit reopens
528,960 numeric source fields, 7,200 supporting-pair certificates,
and 339,570 voltage witness point checks. Both full reports replay
byte for byte on Python 3.11 and 3.12.
[Complete study](../../../../successors/gitt-shared-slope-v1/results/study.json) ·
[Independent audit](../../../../successors/gitt-shared-slope-v1/results/audit.json) ·
[Owner verification](gitt-shared-slope-verification.json)

The five rest labels describe exposed full-cell records from a
reported NMC811/graphite pouch-cell study. Individual electrode
contributions, interfacial overpotentials and prior-pulse memory
remain unresolved. The calculated slope is a descriptive voltage
coefficient. Instrument uncertainty, an authenticated switch clock
and a physical diffusion coefficient remain unestablished.
[Experimental basis for the relaxation coordinate](https://www.osti.gov/servlets/purl/1838039)
