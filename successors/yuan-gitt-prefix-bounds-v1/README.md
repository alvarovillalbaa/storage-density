# Exact three-hour GITT bounds from the observed prefix

The [source study](../yuan-gitt-rest-delay-v1/README.md) verified
200 complete three-hour rests from five cell files. This successor
uses only the prefix through each named delay to infer a range for
the three-hour voltage. The final observation evaluates that range.
Charge uses the negative of measured voltage and discharge uses the
positive voltage so that a relaxing branch is nondecreasing. Concavity
means the rate of that oriented relaxation is nonincreasing. A sum
of same-sign decaying modes at fixed zero current is one example.

Let L and U be the lower and upper oriented reading bounds. Monotonicity
first replaces each L by its running maximum from time zero. The least
concave majorant of those adjusted readings determines whether the prefix
is feasible. A chord between two adjusted lower readings above an upper
reading is an exclusion certificate. For the smallest final value,
extend the feasible majorant horizontally after the last prefix sample.
The minimum thus equals the maximum lower reading.

For times i < j from the prefix and final time T, any final value Y
must satisfy

```text
Y <= U[j] + (T-j) * (U[j]-L[i]) / (j-i).
```

The sharp upper endpoint is the minimum over these pairs. The solver
finds the limiting slope against the concave hull of prior lower
ordinates, then verifies that appending this endpoint gives a feasible
majorant. The minimum, maximum, and their piecewise linear interpolation
are attainable under the shape assumption. The result retains both
endpoint curves and an upper-bound pair. The audit evaluates the
certificates against the observations without repeating the search.

All voltages are read as integral microvolts. The result records
forecast limits in oriented microvolts and the oriented later reading.
The held-out comparison widens the forecast by the reading allowance
to allow error in that reading as well. A midpoint guarantee uses
the halfwidth of this widened interval. A prefix exclusion remains
an outcome rather than a forecast success or miss.

These are retrospective bounds conditional on a shape and a reading
allowance. They neither estimate equilibrium voltage nor identify a
specific diffusion process. The repeated rests share specimen history.
[Publisher archive](https://zenodo.org/records/17201475)
