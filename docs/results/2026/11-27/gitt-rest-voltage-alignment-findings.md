# Relative starting charge from finite-rest GITT voltages

The joint 60 s and 180 s voltage fit permits an initial
discharged-charge span from **0 to 25.807250 mAh** with a ±10 mV
halfwidth and a maximum droop of 64 mV/mAh. The order-only
relaxation gives a necessary upper bound of **25.843056 mAh**
at the same halfwidth. Both delays share one endpoint-bounded
current trajectory and one initial offset per file.
[NMC811/graphite archive](https://data.mendeley.com/datasets/98thdkgp8z/1) ·
[Frozen method](../../../../successors/gitt-rest-voltage-alignment-v1/README.md)

The previously fitted GITT slope model with a local voltage
decline cap gives minimum initial spans of approximately **202.040 mAh**
for equal history and **213.874 mAh** for zero or flexible
history at their respective within-file slope references.
Those requirements are incompatible with the voltage bounds.
The comparison concerns the relative starting-charge span at
the same five file origins under the same current bounds.
[Prior joint-current slope results](gitt-joint-current-findings.md)

## Attainable span under the finite-droop model

Every feasible arm has minimum span zero. The table shows the
maximum, rounded upward to six decimal places. At ±2 mV and
±5 mV the order relaxation also excludes every arm.

| Rest landmarks | ±2 mV | ±5 mV | ±10 mV maximum (mAh) | ±20 mV maximum (mAh) |
| --- | --- | --- | ---: | ---: |
| 60 s | Excluded | Excluded | 25.821313 | 35.224994 |
| 180 s | Excluded | Excluded | 25.807250 | 35.554744 |
| Shared charge path at both delays | Excluded | Excluded | 25.807250 | 35.071869 |

All 38 pulses in each of the five files supply both landmarks.
Voltage ordering compares readings at the same delay. A
contradiction at ±5 mV uses pulses 37 and 38 in the 10-minute
and 32-minute rest records. The voltage bands compare the two
files in opposite order at the two pulse landmarks. The
recorded-current path between those landmarks forces at least
2.54094 mAh of discharge in the 32-minute file and permits at
most 2.08144 mAh in the 10-minute file. Together the four bounds
require a positive net increment of 0.4595 mAh around a closed
cycle. [Exact landmarks and certificates](../../../../successors/gitt-rest-voltage-alignment-v1/results/study.json)

These are conditional constraints on relative discharged charge
in one full-cell archive. Absolute starting SOC, physical voltage
error, the equilibrium voltage curve and electrode-specific
diffusion remain unmeasured by the comparison.
[Verification](gitt-rest-voltage-alignment-verification.json)
