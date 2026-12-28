# Recharge power with equal mean current in a series pair

The [voltage screen](../hakadi-charge-voltage-sizing-v1/README.md)
lets each cell attain its best ten-second mean power at any
current in its archived recharge phases. Equal integrated
charge over ten seconds is a further necessary condition for
series connection. This study requires the mean current to agree.

On each eligible start-time interval between power knots, the
mean current is a quadratic and the mean power is a cubic.
The exact current range includes the quadratic's vertex when
it lies inside the interval. The cubic Bernstein coefficients
bound power throughout the interval. The higher coefficients
give an upper bound and the lower coefficients give a uniformly
available lower bound for that interval. Both are rounded outward.

A pair of start intervals can match mean current precisely when
their ranges overlap. The sweep over the current endpoints
checks the largest sum of upper bounds of such pairs. Any
current in an overlap is attained in both time intervals, so the
largest sum of lower bounds also has an existence witness.
The verification uses an independent quadrature and the reverse
current sweep.

Equality constrains the delivered charge per window. The
windows can have independent times and different current shapes.
The result is a necessary power screen for the separately
recorded cell trajectories.

```sh
python3.12 -B successors/hakadi-charge-matched-mean-v1/run_matched_mean.py seal
python3.12 -B successors/hakadi-charge-matched-mean-v1/run_matched_mean.py capture --freeze-sha256 FREEZE_PIN
python3.12 -B successors/hakadi-charge-matched-mean-v1/run_matched_mean.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
