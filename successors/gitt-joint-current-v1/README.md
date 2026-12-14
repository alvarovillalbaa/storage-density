# One intersample current path per GITT rest record

The [charge-offset study](../gitt-charge-offset-v1/README.md)
tested every pair using charge intervals. Here each of the
five files has one current path supplying all 39 selected
pulse-start charges. The current between adjacent samples
stays within the two recorded endpoint currents.

Consecutive selected starts partition each file's timeline.
The admissible signed charge for a block is its exact integrated
lower and upper current sums. Every charge increment within
that interval is attainable. Mix the two endpoint-bounding
currents in the same proportion on each sample interval in
the block. Assign the measured current at each recorded time.
Adjacent blocks can choose different proportions. The chosen
increments add along the file from its initial offset.

Use one node per initial offset and one per selected pulse.
Each block gives two difference constraints. As in the parent,
a gap between two slope bands requires a minimum absolute
charge separation. A disjunction assigns its direction. For
each fixed set of directions, a positive cycle in the lower
difference constraints excludes a parameter value. Its zero
gives a bound on the achievable offset span or the reciprocal
of achievable slope variation. Best-first search combines the
direction branches. Trapezoidal witnesses and earlier pairwise
bounds supply the initial brackets.

The independent audit rebuilds the path constraints from raw
current, verifies the block and slope witnesses, and rules out
improvement using strict perturbations and an upper-bound
matrix. Inner and outer voltage projections enclose the
full comparison. The result applies to one exposed
[NMC811/graphite data collection](https://data.mendeley.com/datasets/98thdkgp8z/1)
under its declared interpolation support. Actual initial
charge, actual intersample current and causal rest effects
remain unmeasured.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_joint.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_joint.py --freeze-sha256 <pin> --study-sha256 <pin>
```
