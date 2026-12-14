# Add a discharged-charge term to the NASA cutoff model

The original scalar gain multiplies the voltage drop predicted by the
frozen monotone Rint model. This study adds an empirical correction
proportional to charge removed since the initial measured anchor.
Discharge current is clipped at zero at each knot, then integrated by
trapezoids in Ah. The two nonnegative coefficients multiply the
original drop in V and the removed charge in Ah. Their units are
dimensionless and V/Ah, respectively.

The study chooses coefficients on four nominal 1 A cells and transfers
them unchanged to four nominal 2 A cells. The retrospective 2 A
maximum quantifies the headroom of the two-term model on the exposed
records. The zero-throughput boundary reproduces the earlier exact
scalar maxima. The optimizer requires no false stops on right-censored
records. The transfer retains any false stop it produces.

## Exact timing and continuous search

Divide each drop feature by the measured voltage gap between the anchor
and 2.7 V. At a knot, write the weighted drop as an affine function
of mixture `w` between the original feature and the Ah feature after
converting Ah to V. A predicted crossing first occurs when the weighted
drop reaches `b`, the inverse of the overall gain. The axes and all
positive coefficient combinations are covered by `0 <= w <= 1`
and `b > 0`. Zero gain provides the separate no-stop case.

To hit an event window `[L,U]`, `b` must exceed every earlier knot
strictly before `L`, be at least the interpolated drop at `L`,
and be at most the maximum drop by `U`. Equality at `L` can count
when it is the first crossing. A right-censored trace requires
`b` strictly above the largest modeled drop on the entire record.

Each constraint boundary is affine or the upper envelope of finitely
many affine functions of `w`. At a fixed `w`, a sweep of the
open and closed interval endpoints finds the maximum simultaneous
timing count. On an interval of `w`, relaxing each endpoint using
its exact minimum or maximum gives an upper bound. For subdivisions
requiring exact enumeration, order and equality among all active
boundaries can change only at an envelope kink or a line intersection.
Evaluating those mixtures and one point between each adjacent pair
closes the proof, including an optimum at a single boundary point.

A separate right-endpoint score verifies the optimization certificate.
An independent decode checks the selected arms by interpolating their
first crossings directly on all measured traces.

## Replay

Use the protocol digest from the
[owner receipt](../../docs/results/2026/11-25/nasa-cutoff-throughput-verification.json)
and run from this directory.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-freeze-sha256>
```

The [NASA archive](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)
supplies the complete current and time paths and initial voltage anchors.
These inputs yield a conditional reconstruction on the recorded support.
The correction supplies no calibrated chemistry parameter or operating limit.
