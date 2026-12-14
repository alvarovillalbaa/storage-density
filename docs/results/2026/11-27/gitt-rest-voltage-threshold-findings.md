# GITT alignment needs a ±9.45 mV allowance

Across the five archived discharge traces, the smallest uniform allowance for
shared nonincreasing curves at 60 s and 180 s is **±9.45 mV**. Both delays use
the same charge trajectory per file under the recorded current endpoints. All
four threshold brackets closed to the exact fraction
`5319877059831375/562949953421312` mV on the archived voltage representation.
[Frozen method](../../../../successors/gitt-rest-voltage-threshold-v1/README.md) ·
[Source dataset](https://data.mendeley.com/datasets/98thdkgp8z/1)

| Landmarks | Weak-order lower bound | Attained threshold at 64 mV/mAh | Attainable starting-charge span at threshold |
| --- | ---: | ---: | ---: |
| All 380 | 9.45 mV | 9.45 mV | 0 to 25.790063 mAh |
| 370 before pulse 38 | 9.45 mV | 9.45 mV | 0 to 25.799660 mAh |

Reinstating the ten pulse-38 landmarks changes the minimum allowance by
exactly zero. It tightens the maximum starting-charge span by about
0.00960 mAh at that allowance. Both comparisons allow the trajectories and
starting offsets to be refit. The preterminal control uses the same five
files as the full cohort.
[Exact threshold certificates and feasible potentials](../../../../successors/gitt-rest-voltage-threshold-v1/results/study.json)

The weak-order certificate can be read from four 60 s voltages:

| Pulse | 4-minute trace | 32-minute trace |
| --- | ---: | ---: |
| 27 | 3544.4 mV | 3563.3 mV |
| 37 | 2772.5 mV | 2726.9 mV |

Below ±9.45 mV, the pulse-27 voltage bands are disjoint and require the
32-minute trace to have no more cumulative discharge than the 4-minute
trace at that pulse. By pulse 37, the 4-minute trace must have discharged at
least 245.59036 mAh more than at its pulse 27, while the 32-minute trace can
have discharged at most 244.23750 mAh more. The 4-minute trace therefore
remains at least 1.35286 mAh ahead, contrary to the charge ordering imposed
by the pulse-37 voltages. At the threshold the pulse-27 bands touch. The
finite model then has an independently verified fit for both delays.
[Independent certificate audit](../../../../successors/gitt-rest-voltage-threshold-v1/results/audit.json)

The allowance measures fit compatibility under the archived current bounds
and two finite-rest curves. Actual voltage uncertainty, equilibrium OCV,
absolute SOC and transfer to another cell require separate evidence.
[Verification](gitt-rest-voltage-threshold-verification.json)
