# Minimum GITT finite-rest voltage allowance

For the five discharge files in the [sealed alignment study](../gitt-rest-voltage-alignment-v1/README.md), find the least symmetric allowance in mV that admits two shared nonincreasing voltage curves at 60 s and 180 s. Both curves use the same file offsets and the same endpoint-bounded integration of recorded current. The order relaxation imposes weak charge ordering when voltage bands do not intersect. The finite model retains the registered 64 mV/mAh cap and admits a voltage curve at every feasible setting.

The full cohort retains every landmark. The paired control removes both landmarks from pulse 38 in each file before the fit. A separation between the certified intervals shows whether all ten reserved landmarks can be added jointly at the control's allowance. The two cohorts come from the same archive. The allowance describes incompatibility under the stated curves and charge bounds. It does not estimate instrument error, equilibrium OCV or SOC.

For a fixed allowance ε, a directed edge constrains destination charge minus source charge. Current edges are constant. A voltage edge of gap g exists only when g > 2ε. Its weight is zero for the order relaxation and (g − 2ε)/64 mAh for the finite model. At a probe with a positive cycle, the same cycle excludes every ε below the first of two events. An edge disappears at g/2 or the cycle sum reaches zero. Each reported lower bound carries the edge identities and the exact rational event times. Each upper bound carries feasible charge potentials. The finite-model audit constructs voltage curves for charge-offset span extrema.

Start with the archived feasible 10 mV bound. Use 12 bisection probes and at most 24 additional positive-cycle steps at the certified lower endpoint. If this budget leaves a gap, report the enclosure. Freeze the method before capturing the first outcome. The independent audit rereads the source tape and reconstructs each landmark, cycle and upper-fit certificate.

```sh
python3 -B run_threshold.py seal
python3 -B run_threshold.py capture --freeze-sha256 FREEZE_SHA256
python3 -B run_threshold.py replay --freeze-sha256 FREEZE_SHA256 --study-sha256 STUDY_SHA256
python3 -B audit_threshold.py --freeze-sha256 FREEZE_SHA256 --study-sha256 STUDY_SHA256
```
