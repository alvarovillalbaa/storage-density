# Voltage headroom with a certified upper-cap search

The [first reserve attempt](../hakadi-charge-power-headroom-v1.1/results/failure.json)
stopped at the inherited pair for 80 strings. It supplied
about 0.764 W above the TalTech power floor, short of the
registered 1 W sensitivity.

This correction checks the same three counts and preserves
the 100 µA quarter-current tolerance. If a prior pair falls
below the reserve, the power solver bounds the maximum at
the registered upper cap. A sufficient witness then starts
the voltage search. The result retains an exclusion or
an unresolved bracket if the upper-cap power cannot be
shown sufficient.
