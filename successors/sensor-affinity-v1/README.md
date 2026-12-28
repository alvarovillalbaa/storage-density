# Complete thermal sensor-channel affinity

Version `en02/sensor-affinity/1.0.0`, 2026-11-21.

The [protocol](protocol.json), [derivation](reference.md) and
[source review](source-review.md) define an exact finite-data affine relation
between the two literal sensor-voltage channels. Every row in all five complete
thermal traces remains. Gains and offsets are regression parameters, without
temperature, heat, entropy, metrology or native pack interpretation.

The [study](results/study.json) and [separate audit](results/audit.json) pass,
including both complete runtime replays. All five optimal residuals lie between
0.180 and 0.216 mV; each exceeds every authored 0/1/10/100 microvolt budget.
Fifteen actual rows form five matching global dual lower certificates; all
357,830 source residuals supply the upper certificates.

The [findings](../../docs/results/2026/11-21/sensor-affinity-findings.md)
retain every source row and the exact results. The existing data and earlier
outcomes are exposed and reused, not independent confirmation. The entire
portfolio goal remains active.
