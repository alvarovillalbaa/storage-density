# Surface-temperature transfer across discharge rates

At 240 seconds of the labeled 3C discharges, quadratic rate
scaling reduces pooled temperature MAE from 6.791 to 5.186 K
relative to linear scaling after fitting only the paired 1C
traces. It lowers error in 30 of the 36 pairs and five of the
six model-temperature groups. The registered all-group criterion
fails because the cold LG NMC group rises from 5.573 to 16.423 K.
The source measures the middle of the cell surface with a
thermocouple in a temperature-controlled chamber.
[Stanford discharge archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Chamber °C | Model label | Cells | Linear MAE (K) | Quadratic MAE (K) | Quadratic signed error (K) |
|---:|---|---:|---:|---:|---:|
| 5 | LFP | 6 | 1.924 | 0.270 | −0.073 |
| 5 | NCA | 6 | 9.707 | 5.146 | +3.697 |
| 5 | NMC | 6 | 5.573 | 16.423 | +16.423 |
| 25 | LFP | 6 | 1.703 | 0.679 | −0.621 |
| 25 | NCA | 6 | 10.759 | 5.500 | −5.500 |
| 25 | NMC | 6 | 11.078 | 3.101 | −3.101 |

For all 36 pairs, persistence gives 10.177 K and keeping the
1C source term unchanged gives 8.894 K. Current ratios from the
first samples range from 2.998 to 3.142. Using those ratios gives
6.775 K with linear and 5.090 K with quadratic scaling. The same
cold NMC group still worsens, with 16.424 K error under quadratic
scaling and 5.574 K under linear scaling.

## Forecast model and scope

The single-state model uses a temperature rise rate `a`
and relaxes toward the nominal chamber temperature with selected
time constant `τ`. At each candidate `τ`, least squares on the
1C record estimates nonnegative `a`. The 3C forecast starts at
its separate first measured temperature and scales `a` by either
3 or 9. Both laws produce identical calibration predictions at
1C. In nine of 36 fits the finite grid selects the no-exchange
limit. This is a property of the effective fit and grid.

The study compares a temperature sensor response over the first
four minutes of the recorded discharges. It leaves core temperature,
heat capacity, thermal conductance, and reversible and irreversible
heat generation unresolved. Heat-flow measurements or pulse-and-rest
records at multiple rates and matched states would help distinguish
those effects.

An independent reader refits all 36 pairs, checks 1,080 predictions
and reconstructs 210 groups of exact rounded scores. The maximum
temperature difference between the two arithmetic methods is
0.5 nanokelvin after recording.
[Protocol](../../../../successors/stanford-thermal-scaling-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-thermal-scaling-v1/results/study.json) ·
[Verification](stanford-thermal-scaling-verification.json)
