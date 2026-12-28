# How much of a cold LG M50 discharge must be measured for energy transfer?

Compare forecasts of usable terminal work through a fixed cutoff using
three Chen 25 °C discharges as donors for the six Stanford 5 °C traces.
The matched Stanford 25 °C traces provide the room-temperature reference.
For a Stanford donor control, leave out the target's published cell label
at both temperatures before forming the median. All records use the
nominal 1C discharge at approximately 5 A.
[Chen data](https://zenodo.org/records/4032561) ·
[Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

Compare the median donor work through the cutoff with the median donor
remaining work added to the target's measured work through 3.7, 3.6,
or 3.5 V. Use the same five later cutoffs for every anchor. Donor tails,
including their neighboring-sample enclosures, are formed separately for
each donor before taking the median. Report measured work as a fraction
of eventual cutoff work. That fraction is an evaluation of measurement
cost and is computed after prediction. The predictor uses only target
work already measured through its anchor.

For a target work value `y`, the largest possible loss gain is the
greatest distance of the absolute prediction bracket from `y`, less
the distance to the translated bracket. The smallest gain uses the
distance to the absolute bracket, less the greatest distance to the
translated bracket. Both are piecewise affine. The endpoints and midpoints
of the prediction brackets, together with the target bracket endpoints,
suffice to find the extrema. This keeps the same target work in both
errors and encloses gains under the declared sample-bracket model.
Temperature settings, rest protocols and specimen histories delimit the
comparison. Report all cases, including negative and unresolved gains.

Run `python3.12 -B run_cold_prefix.py seal` and `capture --freeze-sha256 PIN`
once. Reproduce with `replay --freeze-sha256 PIN --study-sha256 HASH` and
verify with `audit_cold_prefix.py --freeze-sha256 PIN --study-sha256 HASH`.
The audit recomputes first contacts with Simpson integration and checks the
paired losses by testing the vertices in each prediction and the target
interval partition. See [protocol](protocol.json) for the decision rules.
