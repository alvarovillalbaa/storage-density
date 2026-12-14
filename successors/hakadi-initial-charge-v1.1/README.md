# Uniform initial-charge allowance across the cutoff range

The [alignment study](../hakadi-initial-charge-v1/README.md) tests
registered start offsets across 2.05–3.2 V and gives tight charge
limits at five checkpoint voltages. This follow-up finds the smallest
total-work reversal threshold across the entire cutoff range for
each specimen and cutoff model. The follow-up was selected after
reviewing the first alignment results.

For a fixed specimen, subtracting the maximum slow-trace prefix
work $W_1(h)$ shifts every worst-case total loss by the same amount.
Find the minimum unshifted gap first. For shared cutoff error, the
union of effective cutoffs spans 2.025–3.225 V. With independent
error, the smallest slow stop and largest fast stop use the opposing
cutoff offsets at each nominal voltage. The native voltage ticks
cover the continuous range, including the final endpoint. Keep the
actual nominal and effective cutoffs that attain the minimum.
Invert $W_1(h)$ at the minimum gap with a 1 µAh enclosure, and check
both ends using the independent charge-domain integral. The smaller
bound among the two specimens is the common guarantee.

Run `run_uniform.py seal`, `capture`, `replay` or `audit` with the
recorded pins where applicable. The model tests logged-charge
alignment on the four measured traces.
