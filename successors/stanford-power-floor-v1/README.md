# Joint terminal-voltage and specific-power requirements

The earlier voltage comparison leaves delivered terminal power unconstrained.
Evaluate each of the 72 frozen Stanford discharges from its first step-5
sample through the first touch of either 3.0 V or a specific-power floor.
The registered grid runs from 0 to 700 W/kg by 25 W/kg. At 300 W/kg, compare
the six cells per commercial model at each chamber setpoint, allowing each
cell either of its two recorded currents fixed from the start. The zero-power
arm reproduces the voltage-only comparator. The grid spans the nominal
1C and 3C powers per listed cell mass in the source specification.
[Source data and method](https://doi.org/10.17632/kxsbr4x3j2.2) ·
[Source cohort and provenance](../stanford-discharge-energy-v1/README.md)

Reconstruct loaded voltage and actual recorded current linearly in time.
Divide their product by the model's **listed** cell mass. With positive
voltage and current, endpoint power bounds the minimum throughout each
interval. If both slopes share a sign, the product is monotone. If the
slopes have opposite signs, it is concave. Thus a first failing endpoint
provides a bracket for the first joint violation. Equality counts as a
touch, including at the first sample. Integrate the reconstructed
terminal power through that touch, retaining energy in Wh/kg and the
continuous service duration. Every registered trace must have an observed
voltage touch even with the upper offset. Samples thereafter cannot extend
the uninterrupted service prefix.

Test a constant offset of minus 25, zero, and plus 25 mV. Apply it to both
constraints and to energy. Greater offset extends or preserves the prefix
and raises its energy at each instant, so the two extreme offsets attain
the envelope over all intermediate constant offsets. Taking the maximum of
the two recorded-rate energies preserves monotonicity and both extremal
offsets, even if each rate can have a different offset.

At a grid point, a model leads another if its lowest pessimistic cell energy
exceeds the other's highest optimistic cell energy. For an entire closed
interval between grid points, compare the leader's lower envelope at the
right endpoint with the other's upper envelope at the left. Both envelopes
decrease or stay level as the power requirement rises, so a positive margin
certifies the whole interval. The method may leave an interval unresolved.
The numerical comparisons require a margin above the registered tolerance.
Report medians and specimen extrema, plus counts of cells with a positive
service prefix under either rate in the pessimistic and optimistic arms.

The rate maximum describes two observed fixed-current options for each
specimen. The curves give power available on those original trajectories.
The study does not prescribe current for a constant-power load, interpolate
across rates or evaluate rates after switching. Model, chemistry, cell
construction and listed mass are confounded. The spread is an observed
specimen range under modeled offsets. Calibration uncertainty, pack losses
and generalization to production cells remain unmeasured.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-digest>
python3.12 -B audit.py <recorded-digest>
```

[Findings](../../docs/results/2026/11-26/stanford-power-floor-findings.md) ·
[Verification](../../docs/results/2026/11-26/stanford-power-floor-verification.json)
