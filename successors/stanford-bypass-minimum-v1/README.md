# Guaranteed work from guarded series bypass

This successor adds sharp lower work bounds to the [sharp upper
work study](../stanford-bypass-work-v1/README.md). Both policies use the
same readout biases, modeled converter floor and archived independent
cell curves. Work before the first cutoff cancels in the comparison.

Fix the first cutoff charge. Removing every cell eligible at that
charge and advancing all remaining cuts to their earliest allowable
times gives the lowest possible subsequent voltage. The floor trip
can only move earlier, so this choice also minimizes subsequent work.
An earliest survivor cut can be a right limit of admissible times.
The limiting path allows an infinitesimal delay for each such cut.
If a delayed cut would leave exactly the floor at its limiting charge,
the sign of the post-cut right slope determines whether execution
continues. An instant cut uses the exact right-limit voltage at its
scheduled charge.

Between endpoints of the connected first-hit windows, the set of
first removals and the earliest later cut schedule are constant.
The inherited sharp headroom result identifies arms with attainable
zero gain. In the remaining arms, the first post-cut voltage stays
above the floor throughout any feasible open span. Moving the first
cut to the right removes positive work before the next event. The
infimum for the span is the right-end limit. Singleton points are
checked separately, including simultaneous and zero-charge cuts.

The audit reconstructs first-passage sets from raw voltage chords.
It represents limiting times using a charge and a signed infinitesimal
shift and integrates each surviving stage independently. The minimum
and maximum refer to a reconstructed string at the archived current.
Converter dynamics and performance in a connected pack remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_minimum.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_minimum.py --freeze-sha256 <recorded-pin>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-bypass-minimum-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-bypass-minimum-verification.json)
