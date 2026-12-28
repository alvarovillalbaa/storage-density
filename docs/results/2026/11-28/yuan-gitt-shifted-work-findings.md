# Terminal work stays positive on shifted GITT windows

In all ten archived runs, every positive-width window of matched
logged charge has a positive nominal terminal work deficit. This
includes windows whose endpoints lie between samples or away from the
polarity reversal. The earlier result covered windows starting at the
reversal only.
[Yuan and Stein archive](https://zenodo.org/records/17201475) ·
[Preceding work study](../11-27/yuan-gitt-work-depth-findings.md)

With independent fixed voltage offsets of ±5 mV per branch, eight runs
retain a positive deficit at every window width. The other two admit
a tie under the offsets, with the longest such window in the three-hour
2032h run. Every window at least **1.208 µAh** wide retains a positive
deficit across all ten runs in this sensitivity case. The nominal mean
gap at both limiting windows is exactly 10 mV, the most the assumed
offsets can remove.

| Type | Recorded rest | Limiting window location | Width (µAh) | Share of common support |
| --- | ---: | --- | ---: | ---: |
| 2016griafus | 30 min | Starts at reversal | 0.361836 | 0.001548% |
| 2032h | 180 min | Ends at the common charge limit, 66.605901 mAh | 1.207604 | 0.001813% |

For 2032h, the earlier comparison averages the tail with the preceding
charge and retains a positive deficit. Allowing the start point to
move lowers the uniformly positive count from nine runs to eight
under the fixed offsets.
[Exact windows and support](../../../../successors/yuan-gitt-shifted-work-v1/results/study.json)

The audit reconstructs the charge and discharge work curves from the
archive and verifies all 20 limits, with and without offsets, over
1,401,087 run-level knots. It verifies a witness at each nonzero limit
and proves positivity for all longer windows through a separate check
using suffix minima. The calculation uses the same recorded runs and
reproduces all 40 matched-charge windows from its predecessor.
[Method](../../../../successors/yuan-gitt-shifted-work-v1/README.md) ·
[Audit](../../../../successors/yuan-gitt-shifted-work-v1/results/audit.json) ·
[Verification](yuan-gitt-shifted-work-verification.json)

The results describe archived terminal work under piecewise-linear
interpolation in logged charge. Physical efficiency requires evidence
of matching stored-energy states. The voltage offsets are a sensitivity
assumption, and a causal effect of the rest duration remains unresolved.
