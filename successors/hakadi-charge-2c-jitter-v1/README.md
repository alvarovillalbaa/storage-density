# Independent start-time margin after 2C discharge

The [fixed-start count study](../hakadi-charge-2c-count-v1/README.md)
finds a minimum of 83 strings through the voltage band
4.03655–4.0760 V. This successor perturbs both archived
window starts independently. It tests the band endpoints,
4.0400 V inside the band, and 84 strings at 4.0400 V.
The same fixed-quarter limit, biases and reserve apply.

The [start-offset solver](../hakadi-charge-start-jitter-v1/README.md)
erodes the voltage-safe starts by the radius and bounds
each 2.5 s quarter's mean current over the shifted starts.
It certifies the worst power from piecewise cubic bounds
over the same shifts. Both independent offsets have the
same radius, so their difference can reach twice that
radius. Keep the original 0.1 ms radius grid and 100 ms
ceiling. A closed grid bracket uses a witness below and
a rigorous exclusion at the following tick. An attained
ceiling provides a lower bound beyond the tested grid.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-jitter`
with the freeze and study hashes. The alternate integration
reconstructs the same archive with literal voltage clipping
and exact quadrature and verifies the witness voltage peaks.
The radii quantify independent window-origin errors in an
interpolation model. Timing drift, within-trace sensor lag
and availability along a connected pack's stock trajectory
require different evidence.
