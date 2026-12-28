# Charge reach and mean voltage under simultaneous cold and high rate

The [temperature–rate study](../stanford-temperature-rate-v1/README.md)
compared separate cold and fast measurements with the combined 5 °C,
labeled 3C condition. This successor asks which factor accounts for the
remaining energy error on the same 18 cells. [Stanford discharge data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

For each discharge, energy through the first voltage crossing is `q*u`,
where `q` is extracted charge and `u` is its charge-weighted mean terminal
voltage. Form predictions `p` and `v` for the combined condition by
multiplying the two singly stressed values and dividing by the baseline
value, separately for charge and mean voltage. Then `p*v` exactly equals
the precursor's multiplicative energy prediction. Averaging substitution
orders gives two terms in Wh:

```text
reach = (p - q) * (v + u) / 2
mean_voltage = (v - u) * (p + q) / 2
```

On every offset realization, reach exceeds the absolute voltage term if
both `p*v - q*u` and `p*u - q*v` are positive. The first has sharp endpoint
bounds from the predecessor. The second is positive when the forecast
of charge divided by mean voltage exceeds the observed charge divided by
mean voltage. On a charge-linear voltage chord the derivative of `q*V(q) -
E(q)` is `q*V'(q)`. Thus if the numerator of the mean-voltage derivative
is nonpositive at both ends of every intersected chord, the mean is
nonincreasing throughout the reachable charge interval. Then charge
divided by mean voltage increases and its bounds are attained at the
cutoff endpoints. Otherwise bound the mean conservatively using the
endpoint energy and charge ranges.

The separate matched-charge diagnostic compares four mean voltages
over the same extracted-charge prefix. Using the earliest first crossing
at the raised threshold also makes the prefix available at every offset.
Zero-charge means are undefined. A right-censored crossing is recorded
separately. The two accounting terms do not identify a physical mechanism.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-freeze-sha256>
python3.12 -B audit.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-25/stanford-interaction-attribution-findings.md) · [Verification](../../docs/results/2026/11-25/stanford-interaction-attribution-verification.json)
