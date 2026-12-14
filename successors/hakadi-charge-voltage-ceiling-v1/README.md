# Voltage-conditioned Hakadi recharge power

The [recharge study](../hakadi-charge-power-v1/README.md) bounds mean
charge power from the complete archived recharge phases. Here a
ten-second window is eligible only when its terminal voltage stays
at or below the proposed cap for the entire interval.

Linearly interpolate the reported voltage and current. Their product
is quadratic on each native interval, giving an exact cubic primitive.
For any connected voltage-eligible interval, trim ten seconds from
its right boundary to obtain the eligible window-start interval.
The rolling mean power is cubic between a native time knot and
the next knot in the union of native and ten-second-shifted times.
The voltage crossing introduces an additional endpoint wherever a
start interval cuts one of those pieces.

On each piece the maximum is at least the larger endpoint power
mean and at most the largest cubic Bernstein coefficient. The
runner uses endpoint slopes to obtain those coefficients. The
auditor reparses the original Git blobs, integrates by exact Simpson
quadrature and reconstructs the coefficients from four mean-power
values. Both keep every complete eligible window in the bound.

The sum of each cell's best archived upper bound gives a generous
series-pair ceiling because both phases and window times may differ.
For the [TalTech comparison](../../../solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-findings.md),
an upper bound below its necessary terminal power excludes 79 strings
under the modeled voltage ceiling. The lower endpoint records
attaining archived windows in each independent cell trace.

```sh
python3.12 -B successors/hakadi-charge-voltage-ceiling-v1/run_charge_ceiling.py seal
python3.12 -B successors/hakadi-charge-voltage-ceiling-v1/run_charge_ceiling.py capture --freeze-sha256 FREEZE_PIN
python3.12 -B successors/hakadi-charge-voltage-ceiling-v1/run_charge_ceiling.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
