# Relative charge alignment from finite-rest GITT voltages

Use the five records from the [published NMC811/graphite dataset](https://data.mendeley.com/datasets/98thdkgp8z/1).
After each frozen pulse, take the first actual sample at or after
60 and 180 seconds in the first contiguous low-current run. The
charge coordinate belongs to that reading. Between recorded
currents, keep the same endpoint-bounded current-path assumption
as the [joint-current study](../gitt-joint-current-v1/README.md).

For a common nonincreasing voltage function of discharged charge,
two nonoverlapping voltage bands impose a charge order. The order
relaxation allows equality at the charge boundary. At finite
maximum droop `L`, an interval gap `g` requires at least `g/L`
of charge separation. For finite `L`, the maximum of all curves
`lower_i - L * max(q - q_i, 0)` fits inside every band whenever
the pair conditions hold. Each delay can have its own voltage
function. The joint arm shares the charge trajectory and origins.

Difference constraints link successive current integrals and
voltage landmarks. A positive cycle proves exclusion. For feasible
cases, longest paths between the five initial offsets give lower
bounds on their differences. Attaining coordinate potentials
certify all those bounds. Their pointwise maximum has starting
span equal to the greatest directed difference. The smallest
directed difference gives the maximum starting span by reversing
its sign. The audit checks all graph inequalities and supporting
paths and reconstructs both finite-rest curves.

The widths and droop ceiling are sensitivity choices. The finite
rest landmarks represent recorded voltages, and file offsets
represent relative discharged charge.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_alignment.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_alignment.py --freeze-sha256 <pin> --study-sha256 <pin>
```
