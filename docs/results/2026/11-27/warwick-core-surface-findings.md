# A surface reading can trail a core threshold in the published Warwick curves

In Gulsoy et al.'s Figure 17, the internal sensor exceeds
**30 °C** while the surface stays below it in **14 of 42**
cell-cycle comparisons. All 14 are displayed cycles from
instrumented cell 3. With an additional **±0.25 K** error
allowance per channel, the figure no longer resolves this
30 °C test. The comparison already widens the color bands
to cover the declared picture-coordinate bounds.
[2022 paper, Figure 17](https://wrap.warwick.ac.uk/id/eprint/167265/1/WRAP-In-situ-temperature-monitoring-of-a-lithium-ion-battery-using-an-embedded-thermocouple-for-smart-battery-applications-Gulsoy-22.pdf) ·
[Exact primary comparison](../../../../successors/warwick-core-surface-v1/results/study.json)

An exploratory sweep preserves that outcome. At **31 °C**,
the same cell has a resolved core-above and surface-below
column in **12 of its 14 displayed cycles** even with the
reading errors. The largest lower bound on the simultaneous
core-minus-surface difference is **0.586 K** after those offsets.

| Absolute threshold | Cell-cycle witnesses with graph bounds | With ±0.25 K on each channel |
| ---: | ---: | ---: |
| 29 °C | 0/42 | 0/42 |
| 30 °C | 14/42 | 0/42 |
| 31 °C | 14/42 | 12/42 |
| 32 °C | 3/42 | 0/42 |
| 33–35 °C | 0/42 at each integer | 0/42 at each integer |

The 30 °C comparison uses 5 K above the chamber setpoint.
The Stanford cell and AE-02 fixed-current comparisons use
a rise from the first loaded sample. The Warwick figure
comes from cycling experiments on instrumented cells. The
coarse graph spacing limits timing. At 30 °C, the longest
resolved interval between plotted column centers is about
229 graph seconds before adding channel error. Raw first
contact times and sensor precision remain unresolved.
[Threshold sweep](../../../../successors/warwick-core-surface-v1/thresholds-v1/results/study.json) ·
[AE-02 surface-rise comparison](../../../../../civilian-air-taxi/docs/results/2026/11-27/cell-trace-mission-2c-findings.md)

The newer Warwick release has paired measurements. Release
metadata and the decoded 7z header identify its 2.33 GB
archive as one solid compressed stream. This study reads
the README and bounded header ranges from that release.
Its quantitative results come from the earlier published
figure. Calibration against the newer raw signals and
transfer to a pack remain open.
[Newer data release](https://data.mendeley.com/datasets/bf6fksxpp2/2) ·
[Pinned source and archive inspection](../../../../successors/warwick-core-surface-v1/source.json) ·
[Verification](warwick-core-surface-verification.json)
