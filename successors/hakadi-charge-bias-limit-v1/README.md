# Maximum independent current bias at selected Hakadi caps

The [fixed-bias study](../hakadi-charge-bias-reserve-v1/README.md)
compared a shared current bias with independent ±25 µA
biases. This study fixes the caps and finds the largest
independent radius that preserves the same 1 W reserve.

At each pair of starts the allowable radius is the smaller
of two values. The difference bound is half the unused
100 µA quarter-current allowance. The power bound is the
surplus of terminal power at zero current offset divided by
the sum of the mean cell voltages at their negative voltage
offsets. Each selected window also satisfies the cap at
the positive voltage offset.

Exact bounds on the two quantities guide subdivision of
voltage-eligible start pieces. An actual pair of rational
starts attains each lower bound. The study aims to enclose
the maximum within 0.1 µA without using the selected starts
as evidence beyond their modeled window.
