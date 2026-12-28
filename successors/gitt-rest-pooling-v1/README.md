# Rest-duration pooling of NMC811/graphite voltage slopes

Compare the root-time voltage slope inferred from matching
pulse ordinals in the five GITT records. Preserve all 73 voltage
decisions and the prior per-file nuisance fits. A common slope
here means compatibility of the recorded voltage windows
under the inherited model.
[Published data](https://data.mendeley.com/datasets/98thdkgp8z/1)

First integrate signed discharge `−I` between current samples.
Each interval uses the lower and upper of its two recorded
endpoint currents. With the registered no-overshoot assumption
these bound the charge from that file's first sample. Keep
all 190 pulse starts. Comparing charge ranges does not
determine the unrecorded starting SOC of any file.

Then intersect the directed slope intervals at each
ordinal and residual budget. Their inner intervals consist
of attainable slopes under the prior fits. Their outer
intervals contain every feasible slope. Nonempty inner
overlap certifies a common slope. Disjoint outer intervals
exclude it. Record how much unconstrained slope spread
is necessary, and whether either monotone order can hold.

For the unordered minimum range, the largest lower endpoint
minus the smallest upper endpoint, floored at zero, is both
necessary and sufficient. For a Lipschitz slope trend, each
pair's lower and upper endpoints constrain its permitted
change over the label separation. Under a selected monotone
order, the earlier value may also impose a floor on the
later one. Taking the maximum of these translated lower
bounds constructs a feasible trajectory when each pair
constraint holds. Apply this to outer and inner intervals
to get directed bounds. The audit independently propagates
reachable interval ranges sequentially and tests a symbolic
infinitesimal tightening of each positive optimum.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_pool.py replay --freeze-sha256 <pin>
python3.12 -B audit_pool.py --freeze-sha256 <pin> --study-sha256 <pin>
```

The results concern a full-cell voltage slope. Diffusion,
uncalibrated thermal channels and an independent cell
measurement remain separate evidence.
