# Temperature envelope with per-trace end coordinates

The [initial capture failure](../m50-temperature-voltage-envelope-v1/results/capture-failure.json)
recorded 1,779 instead of 1,791 last-sample charge knots for cell 02.
The reflected axes shared the last curve's total through a generator
closure. Each reflected grid now holds its own total. A regression
fixture requires the interior knot contributed by the shorter trace.

The [original protocol](../m50-temperature-voltage-envelope-v1/README.md)
defines the full and 3.0 V pre-contact domains, the two temperature
channels and the model comparisons. The independent CSV and supporting
slope audit runs against the corrected result. This correction measures
the same previously exposed specimens under the original study question.

Use `python3 -B run_corrected.py replay --freeze-sha256 SHA --study-sha256 SHA`
with the pins in the verification receipt. Use action `audit` with the same
pins for the independently decoded support and resistance proof.
