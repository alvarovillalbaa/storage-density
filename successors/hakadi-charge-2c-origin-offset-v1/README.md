# Minimum opening-charge difference after a recorded 2C discharge

The [widened-origin screen](../hakadi-charge-2c-widened-alignment-v1/README.md)
excludes zero differential opening charge. At the inherited 83-string
size, find the smallest magnitude of a free, signed opening offset
that permits charge-coordinate equality at the start of a qualifying
10 s window. Retain the 4.0400 V and 4.0760 V per-cell caps, 100 µA
quarter-current limit, ±10 µA independent current biases, ±50 µV
voltage biases, nominal channel timing and TalTech terminal-power
requirement with 1 W reserve.

Let `q1` and `q2` be accumulated signed charge from each cell's
first archived discharge sample. If `d` is the cell-1-minus-cell-2
opening difference, the two adjusted coordinates agree at a window
start exactly when `d = q2 - q1`. For fixed starts, attainable `d`
values form the difference of the two inherited charge intervals. An
endpoint uses consistent static bias through the recorded history and
the recharge, plus the corresponding endpoints for transition charge.
Minimize the distance of that interval from zero. Window feasibility
still holds at the worst static corners.

Build a complete continuous start cover from the retained voltage and
quarter-current machinery. On each pair of boxes, the cubic rolling
power controls give an upper bound and the four quarter-current
intervals give a lower bound on mismatch. The two monotone recharge
charge enclosures give a lower bound on the objective. Exact feasible
endpoint and midpoint pairs give upper bounds. Split the longer
interval of the box with the smallest remaining bound. Keep both
endpoints of every split and stop at the frozen precision or budget.

The literal audit repeats the cover with the alternate voltage and
current integration methods and obtains the cubic power controls from
four polynomial samples. The result describes an additive shift in
recorded terminal charge. Physical SOC, AC-deliverable energy, startup
timing tolerance, and a connected series trajectory require separate
evidence. The same two records are used in both cases.
