# How much intersample current freedom does the GITT fit need?

Retain the five current records and 39 voltage-slope windows from
[the joint-current study](../gitt-joint-current-v1/README.md).
Compare the same two voltage-decline cap roles and three history
families. The source is an [NMC811/graphite full-cell dataset](https://data.mendeley.com/datasets/98thdkgp8z/1).

For a block between successive selected starts, integrate the lower
and upper endpoint currents to obtain its charge interval. The interval's
center is the trapezoidal integral. Multiply its half-width by one
common fraction from zero to one across all blocks. Each block can
choose its own current mixture inside the scaled charge interval.
A trajectory attaining any such increment is a convex blend of the
linear interpolant and a path staying between adjacent sampled currents.
Both paths take the measured values at the sample times.

Minimize this fraction for each registered initial-offset span and
slope-rate limit. A difference constraint links each block's charge to
its predecessor. Pairs of disjoint voltage-slope bands require a
minimum absolute charge separation. Branch on the direction of an
unsatisfied separation. In each branch, a positive cycle requires
the fraction to rise to at least the cycle's zero. Best-first search
returns the smallest attainable fraction, or proves exclusion through
the full endpoint-bounded interval.

The independent audit integrates the raw current tape, checks each
feasible trajectory and common slope witness, and excludes strictly
smaller fractions using an upper-bound difference matrix. Check
fraction zero and fraction one against the previous trapezoidal and
joint-current outcomes. The two frozen voltage projections enclose
uncertainty in the minimum. These are retrospective fits under modeled
intersample support. The true current path and absolute initial charge
remain unmeasured.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_width.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_width.py --freeze-sha256 <pin> --study-sha256 <pin>
```
