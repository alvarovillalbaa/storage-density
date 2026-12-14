# A one-minute temperature update during 3C discharge

In 36 archived Stanford discharges, updating a surface-temperature
forecast with one reading at 60 seconds reduces the pooled four-minute
mean absolute error from **5.186 to 0.933 K**. The cold NMC group
improves from **16.423 to 0.300 K**. The anchored model beats the
inherited forecast on 28 of 36 traces and all but one group. At 5 °C,
the LFP group's error rises from 0.270 to 0.603 K, so the registered
all-group criterion fails. [Stanford archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| Cell model label | Chamber °C | Inherited quadratic MAE (K) | 60 s persistence MAE (K) | 60 s update MAE (K) | 120 s update MAE (K) |
|:---|---:|---:|---:|---:|---:|
| LFP | 5 | 0.270 | 2.288 | 0.603 | 0.107 |
| LFP | 25 | 0.679 | 1.759 | 0.302 | 0.073 |
| NCA | 5 | 5.146 | 10.971 | 2.745 | 2.906 |
| NCA | 25 | 5.500 | 9.596 | 1.229 | 1.586 |
| NMC | 5 | 16.423 | 8.291 | 0.300 | 0.483 |
| NMC | 25 | 3.101 | 11.135 | 0.417 | 0.288 |
| Pooled | | 5.186 | 7.340 | 0.933 | 0.907 |

The 60-second update reuses the 1C cooling fit, estimates a
nonnegative constant source term from the early 3C measurement,
and restarts propagation from that measurement. With the same
readings and no chamber exchange, pooled error is 1.467 K. The
120-second update beats its own persistence comparator and the
inherited forecast in all six groups, with two minutes of lead
time. At the earlier measurement, the lead time is three minutes.

## Model exclusion across passive cooling times

At the exact archived readings, all twelve LFP curves warm beyond
the largest endpoint compatible with any fixed passive time constant
and any constant signed source through the origin and 60-second
readings. The nominal gap is 0.051–0.865 K. All nominal exclusions
disappear with independently allowed errors of ±0.25 K at each
reading. The maximum independent per-reading error under which each
nominal exclusion persists ranges from 0.006 to 0.108 K, with a strict
inequality at each threshold. This range describes the comparison's
sensitivity to time-varying measurement errors. A common offset
cancels from the exclusion calculation.

The source is an effective surface rise rate in K/s. The same-cell
archive was used in the parent study and supplies one surface location.
The comparison leaves physical heat generation, additional thermal
states, time-varying ambient exposure and thermocouple uncertainty
unresolved. A new paired-rate campaign with measured ambient,
independent surface readings and a separate heat-flow or relaxation
measurement would test the mechanism and the timing rule.
[Battery energy balance](https://escholarship.org/content/qt9fx5f0h8/qt9fx5f0h8.pdf)

[Protocol](../../../../successors/stanford-thermal-anchor-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-thermal-anchor-v1/results/study.json) ·
[Verification](stanford-thermal-anchor-verification.json)
