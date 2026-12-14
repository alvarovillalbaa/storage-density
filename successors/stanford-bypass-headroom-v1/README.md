# Sharp voltage headroom under guarded series-cell readout

The [guarded energy envelope](../stanford-bypass-guard-v1/README.md)
bounds work under independent constant readout offsets. This
successor identifies whether that work gain is positive for all,
some, or none of the allowed offsets. It reuses the same 12 strings,
four error widths, two drops and three bus floors. These strings
combine stand-alone discharge records in extracted charge.
[Stanford dataset](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

The guarded effective threshold for each cell is any value in
[3 V, 3 V + 2ε]. Its first hit at nonzero extracted charge must
occur on a strict new record low within that band. A return to a
previous low is an excluded endpoint even when immediately followed
by a new low. A cell initially below a threshold can trip at zero.
For any candidate first charge q, the full string has support up to
q, and q can be no later than the earliest of the six latest cuts.

At a candidate q all cells whose latest cut is q must leave. Any
other cell eligible for a first hit at q can independently leave
or stay by choosing its threshold. At least one cell must leave.
Removing all eligible cells minimizes the right-limit bus voltage.
Removing the mandatory subset maximizes it when such a subset
exists. With no mandatory cell, removing the one eligible cell
with the smallest voltage plus bypass drop maximizes it.

For a given choice, positive gain requires the bus floor to be
strictly below both the minimum intact voltage before q and the
voltage just after removal. If both inequalities hold, continuity
provides a positive-length interval of work after the first cutoff.
If either fails, either policy stops by that cutoff. All-cell
removal also fails the positive bus-floor test.

Split charge at observed knots and first-hit window boundaries.
On each open span the allowed removal sets are constant and their
post-removal voltages are affine. The lowest previous intact voltage
at the left endpoint caps each affine curve. Including the intact
voltage within the span changes nothing further because it is affine
and is at least the post-removal voltage at the same charge. Use the
two limits to find the extrema and evaluate boundary points with
their own eligibility. An infimum equal to the bus floor rules out
a universal guarantee only when attained. A supremum equal to the
floor never gives positive gain.

The independent audit parses the source CSV using exact fractions,
checks eligibility directly against each running record and
enumerates every feasible subset on its own partition. It replays
attained minima through the originally feasible first-hit choices.
The result only determines the sign of paired gain in this model.
Gain magnitude, bus readout noise, switching delays, converter
response and behavior in a connected pack remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_headroom.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_headroom.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-bypass-headroom-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-bypass-headroom-verification.json)
