# storage-density

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Energy
<!-- project-family:end -->

Use the [source register](SOURCES.md) for new work. Run `python3 -B successors/source-layout-v2/study.py replay` to check the [version 2 study](successors/source-layout-v2/README.md). Before running historical commands below, [stage the published layout](docs/runbooks/frozen-replay.md). Commands that need Git use the pinned revision in the guide.

Last updated: 2026-12-04

With ±0.00145 total composition error and ±1 J/mol per read,
the LiₓFePO₄ gain limit is 6.179–6.180% across the 720 designs,
for every split between shared and independent composition error.
[Findings](docs/results/2026/12-04/lfp-calorimetry-composition-bias-findings.md) ·
[Verification](docs/results/2026/12-04/lfp-calorimetry-composition-bias-verification.json)

At 300 °C and composition error ±0.00145, the LiₓFePO₄ pair
0.225 and 0.41203125 permits ±6.0% common gain error with
±1 J/mol per read. At ±6.25%, a common gain and offset ambiguity
prevents discrimination for any number of reads in the domain.
[Findings](docs/results/2026/12-04/lfp-calorimetry-three-reads-findings.md) ·
[Verification](docs/results/2026/12-04/lfp-calorimetry-three-reads-verification.json)

At 300 °C the LiₓFePO₄ composition pair 0.225 and 0.4175
separates the sixth-degree law from three quintics in a differential
enthalpy comparison. With ±1 J/mol per read, a composition halfwidth
of 0.00145 admits the pair and 0.00150 excludes every registered pair.
[Findings](docs/results/2026/12-04/lfp-calorimetry-pair-findings.md) ·
[Verification](docs/results/2026/12-04/lfp-calorimetry-pair-verification.json)

Both frozen 260 °C reference laws exclude degree-five excess entropy
across the original LiₓFePO₄ closure and contact bands. On the quintic
reference the upper 300 °C contact is still excluded from 0.45485 to 0.50.
[Findings](docs/results/2026/12-03/lfp-quintic-exclusion-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-quintic-exclusion-verification.json)

Two retuned quintic LiₓFePO₄ laws nearly recover the original bands.
Keeping both closures leaves a gap below the upper 300 °C contact
band of at most 0.000225 in lithium fraction. Keeping both contacts
puts the Li-poor closure within 0.151 °C of its band.
[Findings](docs/results/2026/12-03/lfp-entropy-quintic-margin-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-entropy-quintic-margin-verification.json)

A sixth-degree excess-entropy correction fits both LiₓFePO₄ dome
closures and both 300 °C coexistence contacts. The upper contact is
0.45637–0.45685. The model's minimum warming curvature is 1.21% of
the ideal-site rate.
[Findings](docs/results/2026/12-03/lfp-entropy-degree-six-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-entropy-degree-six-verification.json)

The entire quartic excess-entropy family on either frozen 260 °C
LiₓFePO₄ reference fails the joint closure and 300 °C contact bands
under positive warming curvature. The quintic branch has a positive
tangent remainder over both graphical contact bands.
[Findings](docs/results/2026/12-03/lfp-entropy-retuning-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-entropy-retuning-verification.json)

A quartic excess-entropy correction fits both LiₓFePO₄ closure
temperatures and compositions on the frozen quintic reference.
Its higher Li-poor coexistence contact at 300 °C is 0.42605–0.43037,
below the 0.455–0.50 band read from Figure 6.
[Findings](docs/results/2026/12-03/lfp-quartic-entropy-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-quartic-entropy-verification.json)

A cubic excess-entropy correction matches the two LiₓFePO₄ closure
temperatures. For either frozen 260 °C fit, the whole cubic family
misses the Li-poor closure composition when required to match both
drawn temperature bands.
[Findings](docs/results/2026/12-03/lfp-excess-entropy-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-excess-entropy-shape-verification.json)

With fixed excess energy, the quartic and quintic LiₓFePO₄ fits
close the Li-rich gap at 270.07 and 271.51 °C, below the 276–286 °C
reading band from Figure 6. Neither fit can match both dome
temperatures with a single warming multiplier.
[Findings](docs/results/2026/12-03/lfp-temperature-transfer-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-temperature-transfer-verification.json)

With ideal site entropy, quartic free energy cannot reproduce
both LiₓFePO₄ coexistence gaps at 260 °C within ±0.02 of the four
registered contacts. Its first global fit requires a Li-fraction
radius of about 0.02098876. A quintic fits the nominal contacts.
[Quartic threshold](docs/results/2026/12-03/lfp-quartic-tolerance-findings.md) ·
[Verification](docs/results/2026/12-03/lfp-quartic-tolerance-verification.json) ·
[First study](docs/results/2026/12-03/lfp-gap-topology-findings.md)

The last four regular-solution grid cases have a certified unique
uniform minimum. The periodic upper bound at interaction 3 and mean
0.15 is 0.01, and the free-endpoint upper bound at interaction 4 is
0.5. All 1,470 states are classified for each boundary condition.
[Findings](docs/results/2026/12-03/continuous-composition-dual-findings.md) ·
[Verification](docs/results/2026/12-03/continuous-composition-dual-verification.json)

Mass-conserving profile relaxation raises the last two coexistence
lower bounds. The periodic lower bound at interaction 3 and mean 0.15
rises to 0.009863129283, and the free-endpoint lower bound at interaction
4 rises to 0.490814636596.
[Findings](docs/results/2026/12-03/relaxed-composition-witness-findings.md) ·
[Verification](docs/results/2026/12-03/relaxed-composition-witness-verification.json)

Refined transition bounds resolve 12 of the 16 remaining coexistence
grid cases. At interaction 3 and mean 0.20, the free upper bound falls
to 0.25. At interaction 6 and mean 0.10, it falls to 1.6. Two cases
remain open in each boundary condition.
[Findings](docs/results/2026/12-03/optimized-composition-offset-findings.md) ·
[Verification](docs/results/2026/12-03/optimized-composition-offset-verification.json)

Charging the full minimum-to-maximum composition span tightens the
ten upper coexistence bounds by 1.87–35.11%. Four free-endpoint cases
and two periodic cases gain a certified uniform minimum. At interaction
4 and mean 0.15, the free upper bound falls from 1.476699358 to 0.958268996.
[Findings](docs/results/2026/12-03/complete-composition-path-findings.md) ·
[Verification](docs/results/2026/12-03/complete-composition-path-verification.json)

Retiming the nominal Hakadi starts at 149 mAh and the full terminal
reserve supports 16.41 ms of entirely common clock error and excludes
16.42 ms across 4.06035–4.0760 V per cell. The direct 25% common-error
case retains unresolved start boxes.
[Findings](docs/results/2026/12-04/hakadi-charge-2c-retimed-clock-findings.md) ·
[Verification](docs/results/2026/12-04/hakadi-charge-2c-retimed-clock-verification.json)

For the fixed 83-string recharge pair at 149 mAh and full terminal
reserve, any split between common and independent start error gives
the same 15.7471–15.7472 ms bracket across 4.06035–4.0760 V per cell.
The first excluded radius fails under a shared shift in the third quarter.
[Findings](docs/results/2026/12-04/hakadi-charge-2c-shared-clock-findings.md) ·
[Verification](docs/results/2026/12-04/hakadi-charge-2c-shared-clock-verification.json)

At 83 strings and 149–150 mAh of opening allowance, the archive supports
±15.7471 ms of independent start error per trace and excludes ±15.7472 ms.
This bracket holds at caps of 4.06035–4.0760 V per cell through the full
terminal reserve.
[Findings](docs/results/2026/12-03/hakadi-charge-2c-jitter-transition-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-2c-jitter-transition-verification.json)

At 4.0760 V per cell and 83 strings, the minimum opening-charge allowance
on the 0.001 mAh grid is 148.753 mAh for ±15.7 ms start error and
152.381 mAh for ±15.8 ms. Both minima hold with the full terminal reserve.
[Findings](docs/results/2026/12-03/hakadi-charge-2c-jitter-allowance-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-2c-jitter-allowance-verification.json)

With 83 strings and one fixed opening-charge correction, the 4.0600 V
cap admits at most ±1.1 ms of independent start error per trace on the
0.1 ms grid. At 4.0760 V the two requirement corners give ±1.8 ms and
±15.7 ms. The latter witness also meets the full terminal reserve.
[Findings](docs/results/2026/12-03/hakadi-charge-2c-offset-jitter-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-2c-offset-jitter-verification.json)

Accounting for the energy of crossing intermediate compositions
tightens all ten interval-valued complementary stiffness pairs.
Another 32 free-endpoint cases and 16 periodic cases have a unique
uniform minimum. At interaction 6 and mean 0.01, the free upper
threshold falls from 0.006466796 to 0.000418089.
[Findings](docs/results/2026/12-03/composition-path-findings.md) ·
[Verification](docs/results/2026/12-03/composition-path-verification.json)

At 83 strings and 150 mAh of opening-charge allowance,
the post-2C recharge archive supplies at most 912.442 W
at 4.0400 V per cell. At 4.0760 V it supplies at least 922.439 W.
[Findings](docs/results/2026/12-03/hakadi-charge-2c-offset-power-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-2c-offset-power-verification.json)

At 148 and 150 mAh of opening-charge allowance, the first
admissible cap on the 0.1 mV grid is 4.0600 V per cell, with
or without the 1 W reserve. Each case excludes 4.0599 V.
[Findings](docs/results/2026/12-03/hakadi-charge-2c-offset-voltage-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-2c-offset-voltage-verification.json)

Bounding the largest composition a competing profile can reach
certifies 26 additional uniform minima with free endpoints and
18 with periodic boundaries. At interaction 6 and mean 0.01,
the free-endpoint upper threshold falls from 1.323727 to 0.006467.
[Findings](docs/results/2026/12-03/peak-composition-findings.md) ·
[Verification](docs/results/2026/12-03/peak-composition-verification.json)

In the one-dimensional regular-solution model, a periodic
boundary divides the critical stiffness by four. At the same
stiffness, 127 more grid states have a unique uniform minimum
than with free endpoints.
[Findings](docs/results/2026/12-03/periodic-gradient-findings.md) ·
[Verification](docs/results/2026/12-03/periodic-gradient-verification.json)

At 83 strings, the minimum opening-charge difference is
about 151.62 mAh at 4.0400 V per cell and 147.63 mAh at
4.0760 V. Both bounds have a width below 0.01 mAh.
[Opening-charge offset](docs/results/2026/12-03/hakadi-charge-2c-origin-offset-findings.md)

Allowing the static current bias and ±4 A phase-transition
sensitivity leaves all string counts excluded at caps up to
4.0760 V when the recorded 2C discharges define the origin.
[Widened common-origin screen](docs/results/2026/12-03/hakadi-charge-2c-widened-alignment-findings.md)

At caps up to 4.0760 V, the post-2C screen excludes every
finite count under equal nominal net charge from the two
observed discharge starts and the fixed-quarter current test.
[Complete common-origin screen](docs/results/2026/12-03/hakadi-charge-2c-aligned-count-findings.md)

At 83 strings and 4.0760 V per cell, the post-2C screen
has at least 147.62 mAh of net charge mismatch when the
two archives are based at their measured discharge starts.
[Earlier cycle-origin bounds](docs/results/2026/12-03/hakadi-charge-2c-cycle-origin-findings.md)

The post-2C charge-power windows at 83 strings occur late
in the two archived recharges. Every potential pair at
4.0760 V has at least 128.88 mAh more cumulative input
in cell 2 when measured from the recorded phase origins.
[Recharge progress coordinates](docs/results/2026/12-03/hakadi-charge-2c-progress-findings.md)

The 83-string recharge witness retains ±25.8 ms of
start error under ±20 ms of additional voltage-to-current lag.
It retains that start margin at the ±500 ms sensitivity probe
for caps of at least 4.03565 V through 4.0760 V per cell.
[Post-2C channel timing](docs/results/2026/12-03/hakadi-charge-2c-channel-lag-findings.md)

After 2C discharge, 83 Hakadi strings tolerate ±25.8 ms of
independent start error per trace from 4.03545 to 4.0760 V
per cell. An 84th string leaves the radius at 25.8 ms at
4.0400 V.
[Post-2C start-time certificates](docs/results/2026/12-03/hakadi-charge-2c-jitter-findings.md)

With both recharge traces following discharge at 2C, 83
strings are the minimum for the fixed-start charge screen
at caps from 4.03655 to 4.0760 V per cell.
[Post-2C count certificates](docs/results/2026/12-03/hakadi-charge-2c-count-findings.md)

Requiring both Hakadi recharge traces to follow a 2C
discharge excludes the three selected cases even at fixed
start times. After 1C in both cells, the pooled radii are
retained for all three cases.
[Preceding-discharge sensitivity](docs/results/2026/12-03/hakadi-charge-history-findings.md)

The three selected Hakadi cases tolerate independent start
shifts of ±23.0, ±10.5 and ±28.2 ms per trace on the 0.1 ms
grid, under the fixed-quarter current condition and 1 W reserve.
[Start-time uncertainty](docs/results/2026/12-03/hakadi-charge-start-jitter-findings.md)

On the 100 ms grid, the first Hakadi moving-average
durations meeting the 100 µA gap and 1 W reserve are
9.7 s, 9.5 s and 8.9 s for the three selected cases.
[Exact duration grid](docs/results/2026/12-03/hakadi-charge-rolling-span-findings.md)

With the same fixed-quarter limit and reserve, the minimum
peak under a moving 2.5-second mean is 0.703–0.712 mA
across the selected cases. The moving window leaves all
three cases above the 100 µA limit.
[Moving-average current gap](docs/results/2026/12-03/hakadi-charge-rolling-gap-findings.md)

Even with the 100 µA quarter-current limit and the 1 W
reserve, the smallest aligned instantaneous current gap
exceeds 9 mA at all three selected Hakadi caps.
[Instantaneous current gap](docs/results/2026/12-03/hakadi-charge-instantaneous-gap-findings.md)

At 4.0400 V per cell, the maximum modeled independent
current-bias radius for a 1 W reserve is 20.696–20.796 µA
with 81 strings and 46.926–47.012 µA with 82.
[Bias limits](docs/results/2026/12-03/hakadi-charge-bias-limit-findings.md)

At 81 strings with a modeled 1 W reserve, the minimum cap
is 4.0374 V per cell with shared ±25 µA of current bias and
4.0468 V with independent biases of the same size. Both
cases use ±50 µV of voltage bias per cell.
[Bias reserve study](docs/results/2026/12-03/hakadi-charge-bias-reserve-findings.md)

At 4.0706 V per cell, the maximum archive margin for 80
strings is 25.154–25.884 mW. Adding 1 mV changes that
maximum by less than 1 mW. A modeled 1 W reserve first
qualifies at 4.0753 V with the same 100 µA tolerance.
[Power headroom](docs/results/2026/12-03/hakadi-charge-power-headroom-findings.md)

At 100 µA of allowed quarter-current difference, 80, 81
and 82 two-cell strings first qualify at 4.0706, 4.0374
and 3.9812 V per cell. Each previous 0.1 mV grid tick
is excluded.
[Voltage crossover](docs/results/2026/12-03/hakadi-charge-voltage-tolerance-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-voltage-tolerance-verification.json)

At 100 µA of allowed difference per quarter, the four TalTech
charge caps give archive minima of 82, 81, 81 and 80 strings.
The tolerance needed for 80 strings falls from about 3,087 µA
at 4.0650 V to 423 µA at 4.0704 V.
[Findings](docs/results/2026/12-03/hakadi-charge-quarter-tolerance-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-quarter-tolerance-verification.json)

At 120 two-cell strings and 4.1000 V per cell, no archived
window pair clears the TalTech power floor with exact agreement
in all four 2.5-second quarters. The exclusion also covers
every tighter voltage cap and smaller count.
[Findings](docs/results/2026/12-03/hakadi-charge-quarter-frontier-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-quarter-frontier-verification.json)

At the four TalTech charge voltage caps, the next two string
counts above each half-window minimum also fail exact agreement
in all four 2.5-second quarters. The resulting necessary counts
range from 83 to 85 strings.
[Findings](docs/results/2026/12-03/hakadi-charge-quarter-exact-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-quarter-exact-verification.json)

The four minima from the half-window screen cannot match all
four 2.5-second means as well. At 4.10 V and 80 strings, even
with exact agreement in both five-second halves, the minimum
worst-quarter difference is 20.348–20.461 µA.
[Findings](docs/results/2026/12-03/hakadi-charge-quarter-window-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-quarter-window-verification.json)

The ten-second charge screen with equal integrated current in both
halves requires 82 strings at 4.0227 V per cell, 81 throughout
4.0650–4.0704 V, and 80 at 4.1000 V for the TalTech power floor.
[Findings](docs/results/2026/12-03/hakadi-charge-count-frontier-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-count-frontier-verification.json)

Matching both five-second halves excludes exact charge agreement
at 4.0704 V per cell for 80 Hakadi strings in the TalTech trace
model. The smallest half-window difference is 12.7045–13.5268 µA.
An archived match reaches the power floor at a 4.10 V cap.
[Findings](docs/results/2026/12-03/hakadi-charge-half-window-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-half-window-verification.json)

Requiring the same ten-second charge in each cell raises the
80-string TalTech voltage crossover to 4.0701–4.0704 V per cell.
At the previous 4.0650 V cap the equal-charge model excludes 80.
The full-archive count floor stays at 80.
[Findings](docs/results/2026/12-03/hakadi-charge-matched-mean-findings.md) ·
[Verification](docs/results/2026/12-03/hakadi-charge-matched-mean-verification.json)

Across the full Hakadi recharge archive, the refined ten-second
upper bound is 11.544831 W per series pair. It excludes 79 strings
from the TalTech charge requirement. With independent window
currents, the 80-string voltage crossover lies at 4.0649–4.0650 V.
[Findings](docs/results/2026/12-03/hakadi-charge-voltage-ceiling-findings.md) ·
[Power verification](docs/results/2026/12-03/hakadi-charge-voltage-ceiling-verification.json) ·
[Sizing verification](docs/results/2026/12-03/hakadi-charge-voltage-sizing-verification.json)

The four archived Hakadi recharges give a generous 11.603391 W
ten-second power ceiling per series pair. With 90% charging
conversion that ceiling excludes 55 and 56 strings from closing
the fixed TalTech export paths.
[Charge measurements](docs/results/2026/12-03/hakadi-charge-power-findings.md) ·
[TalTech comparison](https://github.com/alvarovillalbaa/solar-capture/blob/e1813c4bd050a117ab8b184f4112b044b40a8952/docs/results/2026/12-03/pv-hakadi-charge-join-findings.md)

With 79 identical series strings, the exact TalTech charge threshold
requires 11.553589 W at the terminals per string. The earlier
11.603391 W bound allowed that rating. The dispatch witness uses
54.338408 Wh of deliverable stock.
[Dispatch findings](https://github.com/alvarovillalbaa/solar-capture/blob/e1813c4bd050a117ab8b184f4112b044b40a8952/docs/results/2026/12-03/pv-hakadi-charge-threshold-findings.md)

An upward correction shared by two consecutive GITT readings
fits all six previously excluded rests at ±1 mV. The minimum
corrections are 0.210–0.460 mV. One reading suffices in three rests.
[Findings](docs/results/2026/12-03/yuan-gitt-block-bias-findings.md) ·
[Verification](docs/results/2026/12-03/yuan-gitt-block-bias-verification.json)

The fixed-grid stock study bounds the maximum usable work for
60 count, rate, voltage-grid and common-error cases. EN-03
compares those bounds with the verified TalTech dispatch bracket.
[Producer method](successors/hakadi-grid-stock-v1/README.md) ·
[Verification](docs/results/2026/12-03/hakadi-grid-stock-verification.json) ·
[Dispatch findings](https://github.com/alvarovillalbaa/energy-orchestration/blob/ca2fbde3d0d57a7fcc58bf2f831e1f2b4c1b947a/docs/results/2026/12-03/solar-hakadi-grid-stock-findings.md)

With one known missing reading, the 13-read GITT clock preserves
190 three-hour forecasts at ±10 mV. Adding a reading at second
7199 restores all 193. With the full first minute, three of the
six original shape exclusions survive every single reading loss.
[Study](successors/yuan-gitt-single-drop-v1/README.md) ·
[Findings](docs/results/2026/12-03/yuan-gitt-single-drop-findings.md) ·
[Verification](docs/results/2026/12-03/yuan-gitt-single-drop-verification.json)

The reconstructed Hakadi traces certify one cutoff over the full
0–2 s equivalent timer range. At 105 strings and 1C the band is
3.700900–3.711299 V. At 55 strings and 2C it narrows to
3.508200–3.510001 V for the same TalTech power and stock requirements.
[Findings](docs/results/2026/12-02/hakadi-fixed-cutoff-band-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-fixed-cutoff-band-verification.json)

After two hours of GITT rest, 13 evenly spaced readings preserve
all 193 three-hour forecasts at ±10 mV under the two-discard
model. Keeping the full first minute raises the total to 73
and also preserves all six zero-discard shape incompatibilities.
[Study](successors/yuan-gitt-sampling-v1/README.md) ·
[Findings](docs/results/2026/12-02/yuan-gitt-sampling-findings.md) ·
[Verification](docs/results/2026/12-02/yuan-gitt-sampling-verification.json)

Allowing up to two arbitrary readings under the original
±1 mV GITT allowance recovers all six excluded discharge
rests. Held-out coverage rises from 194 to 200 at each delay.
The ±10 mV midpoint target is still met by 180 rests at
one hour and 193 at two hours.
[Study](successors/yuan-gitt-sparse-reading-v1/README.md) ·
[Findings](docs/results/2026/12-02/yuan-gitt-sparse-reading-findings.md) ·
[Verification](docs/results/2026/12-02/yuan-gitt-sparse-reading-verification.json)

For three-hour GITT voltage forecasts under ±1 mV reading allowance,
the exact shape model reaches a ±10 mV forecast halfwidth in 180 of
200 rests at one hour and 193 at two hours. Six discharge prefixes
fail the model. At ±5 mV no tested prefix meets the forecast target.
[Findings](docs/results/2026/12-02/yuan-gitt-prefix-bounds-findings.md) ·
[Verification](docs/results/2026/12-02/yuan-gitt-prefix-bounds-verification.json)

The traced discharge power falls below the TalTech requirement
at the old critical cutoffs and derating factors. Reoptimizing
cutoff keeps 105 strings at 1C and 55 at 2C across 0–2 equivalent
seconds.
[Power findings](docs/results/2026/12-02/hakadi-persistence-power-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-persistence-power-verification.json)

At the two critical Hakadi voltages, positive persistence
suppresses the isolated first contact and lifts the energy
calculation above the 54.744 Wh TalTech stock reference.
At 2C, a different voltage-side work jump persists from
about 367.294 ms equivalent through the tested 2 s.
[Findings](docs/results/2026/12-02/hakadi-cutoff-persistence-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-persistence-pair-verification.json)

The continuous Hakadi series model exhibits first-contact work
jumps at 3.7113 V and 3.5098 V for the 1C and 2C TalTech sizing
cases. At the critical derating factors these jumps move the
available work below the dispatch witness. The exact derating
suprema are about 0.318459252% and 0.109669010%, both unattained.
[Findings](docs/results/2026/12-02/hakadi-continuous-cutoff-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-cutoff-limits-verification.json)

At a 3.000 V cutoff, the reconstructed two-cell Hakadi series pairs
leave 0.158 Wh at 1C and 0.101 Wh at 2C after the first cell trips.
Independent ±25 mV cutoff offsets and up to 50 mAh initial charge
advance raise the maximum stranded work there to 0.427 and 0.370 Wh.
[Study](successors/hakadi-series-window-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-series-window-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-series-window-verification.json)

Hakadi cell 1 needs 25.332 mV at the nominal zero shift, which
excludes all intervals centred there at the 25 mV threshold.
From the tested −50 mAh edge, fitted terminal pulse gain extends
the largest admissible alignment interval by about 1 mAh.
Cell 2 retains its full-range certificate.
[Study](successors/hakadi-alignment-budget-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-alignment-budget-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-alignment-budget-verification.json)

The Hakadi terminal-window exchange provides 1,404 first-contact
work and power-floor windows across 2.05–3.80 V. EN-03 uses it to
compare energy and discharge-power scaling against an ideal solar
buffer.
[Exchange](successors/hakadi-terminal-window-exchange-v1/README.md) ·
[FND-01 manifest](successors/hakadi-terminal-window-exchange-v1/artifact-manifest.json) ·
[Verification](docs/results/2026/12-02/hakadi-terminal-window-exchange-verification.json)

One calibration across ±50 mAh needs 30.836 mV early and
30.817 mV at pulse end on Hakadi cell 1 after optimizing pulse
gain. The +50 mAh refits still exceed 28.2 mV. The fitted pulse
reduces cell 2's fixed-calibration errors to 7.035 and 7.087 mV.
[Study](successors/hakadi-robust-pulse-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-robust-pulse-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-robust-pulse-verification.json)

Across ±50 mAh at zero pulse gain, the worst refitted error
is 28.394 mV for Hakadi cell 1 and 10.605 mV for cell 2. One
affine fit in nominal charge raises those values to 30.836
and 10.971 mV. Cell 1 reaches the 25 mV threshold only through
the certified crossing near −6.601503 mAh.
[Study](successors/hakadi-zero-gain-alignment-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-zero-gain-alignment-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-zero-gain-alignment-verification.json)

Refitting over the 0.15–1.20 Ah interval brings both Hakadi cells
below 25 mV with a common pulse gain at the archived alignments.
Cell 1's maximum error is 24.449 mV early and 24.408 mV at pulse
end. The common-gain penalty relative to the separate optima is
0.346572–0.347648 mV early and about 0.242772 mV at pulse end.
[Study](successors/hakadi-continuous-refit-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-continuous-refit-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-continuous-refit-verification.json)

Across 0.15–1.20 Ah, the frozen Hakadi fits reach 37.948–39.225 mV
error on cell 1 even though all eight fit anchors are below
14.562 mV. Cell 2 stays below 7.785 mV. The common-gain witnesses
have smaller continuous maxima than the separate-gain witnesses
in both windows and cells despite larger anchor errors.
[Study](successors/hakadi-continuous-residual-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-continuous-residual-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-continuous-residual-verification.json)

For the two archived Hakadi cells, the minimum worst-cell fit penalty
for one shared gain is 0.456–0.600 mV early and 0.120–0.337 mV at
pulse end, relative to each cell's exact separate fit. Both intervals
exclude zero with independent charge alignment and affine voltage backgrounds.
[Study](successors/hakadi-common-gain-refinement-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-common-gain-refinement-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-common-gain-refinement-verification.json)

The predecessor found a shared pulse gain could keep the extra worst-cell
1C–2C voltage error within 0.965 mV early and 0.735 mV at pulse end when
each cell has independent charge alignment and an affine background.
Its bounds included zero for both windows.
[Study](successors/hakadi-common-pulse-gain-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-common-pulse-gain-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-common-pulse-gain-verification.json)

For both Hakadi cells, an affine charge background fits the
1C–2C voltage difference below 25 mV at zero pulse gain. A
fitted pulse gain still improves cell 2 by at least 2.485 mV
early and 2.928 mV at pulse end. Cell 1's improvement remains
unresolved within 0.258 mV.
[Study](successors/hakadi-affine-pulse-v1/README.md) ·
[Findings](docs/results/2026/12-02/hakadi-affine-pulse-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-affine-pulse-verification.json)

For both Hakadi cells and both pulse windows, a positive multiplier
on the measured pulse contribution worsens the sustained 1C–2C
voltage fit at every shared charge shift within ±50 mAh. At zero
pulse gain the minimum error is 37.020–37.481 mV in cell 1 and
16.600–17.039 mV in cell 2.
[Findings](docs/results/2026/12-02/hakadi-pulse-gain-findings.md) ·
[Verification](docs/results/2026/12-02/hakadi-pulse-gain-verification.json)

The end of the nominal 10-second Hakadi pulses leaves at least
58.624 and 38.601 mV of sustained-voltage mismatch in the two
cells with shared ±50 mAh alignment and recorded current.
Only cell 2 reaches 25 mV at pulse end with independent shifts
and zeroed idle current in the charge coordinate.
[Study](successors/hakadi-pulse-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-28/hakadi-pulse-transfer-findings.md) ·
[Verification](docs/results/2026/11-28/hakadi-pulse-transfer-verification.json)

Across 2.05–3.2 V, both Hakadi specimens retain a positive 1C–2C
terminal work gap through a 34.392 mAh start-alignment difference
with a shared cutoff shift. Independent shifts reduce the common
alignment allowance to 9.536 mAh.
[Findings](docs/results/2026/11-28/hakadi-initial-charge-findings.md) ·
[Verification](docs/results/2026/11-28/hakadi-initial-charge-verification.json)

In the paired Hakadi sodium-ion traces, earlier cutoff dominates
the 1C-to-2C work loss in both specimens from 2.4297 through 3.2 V
when the ±25 mV cutoff offset is shared. At 3.0 V the guarantee
holds through a differential cutoff allowance of 49.6 mV in one
specimen and 37.3 mV in the other.
[Findings](docs/results/2026/11-28/hakadi-sodium-coupled-cutoff-findings.md) ·
[Verification](docs/results/2026/11-28/hakadi-sodium-coupled-cutoff-verification.json)

In the published Hakadi pack test at −5 °C, the 16.0 V charging
regime yields 31 complete pulses versus 24 for lead-acid. With
the test's five-minute rests, the first additional pulse completes
2 h 1 min 45 s after the scheduled start. At −15 °C, the reported
lead-acid count is 11 and each sodium regime completes at most one.
[Findings](docs/results/2026/11-28/cvut-cold-pulse-counts-findings.md) ·
[Verification](docs/results/2026/11-28/cvut-cold-pulse-counts-verification.json)

Four room-temperature Hakadi sodium-ion discharges retain
55.2–59.4% of their measured 2.0 V work at a 3.0 V cutoff.
All four retain at least 80% through a 2.545597 V cutoff under
the adjacent-sample and ±25 mV sensitivity model.
[Study](successors/hakadi-sodium-voltage-window-v1/README.md) ·
[Findings](docs/results/2026/11-28/hakadi-sodium-voltage-window-findings.md) ·
[Verification](docs/results/2026/11-28/hakadi-sodium-voltage-window-verification.json)

Measured target work through 3.6 V reduces mean error to 1.305 Wh
from 5.339 Wh when transferring energy through 3.2 V from Chen's
25 °C discharges to Stanford's 5 °C discharges. Measuring deeper
through 3.5 V raises it to 1.442 Wh. Same-temperature Stanford
donors at the 3.6 V anchor give 0.297 Wh.
[Study](successors/m50-cold-prefix-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-28/m50-cold-prefix-transfer-findings.md) ·
[Verification](docs/results/2026/11-28/m50-cold-prefix-transfer-verification.json)

Measuring each target LG M50 through 3.7 V before transferring
later energy from the other lab lowers 3.2 V error to 0.672 Wh
for Chen cells and 0.734 Wh for Stanford cells. Scaling the
remaining energy by the early-window ratio worsens both
directions at 3.0 V.
[Study](successors/m50-prefix-lab-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-28/m50-prefix-lab-transfer-findings.md) ·
[Verification](docs/results/2026/11-28/m50-prefix-lab-transfer-verification.json)

Across every 3.0–3.2 V cutoff on six LG M50 cell-current traces,
the frozen surface-temperature term improves delivered-energy
estimates. Worst error falls from 343 to 199 mWh. All corrected
predictions still overestimate delivered energy.
[Study](successors/m50-temperature-cutoff-v1/README.md) ·
[Findings](docs/results/2026/11-28/m50-temperature-cutoff-findings.md) ·
[Verification](docs/results/2026/11-28/m50-temperature-cutoff-verification.json)

At 2.5 and 5 A, a bounded temperature correction selected on
the other two LG M50 cells improves all three held-out cells.
With first-sample alignment, worst voltage error falls from
28.295 to 16.704 mV and worst cumulative work error from
76.326 to 42.065 mWh. All donor fits reach +5 mV/K.
[Study](successors/m50-temperature-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-28/m50-temperature-transfer-findings.md) ·
[Verification](docs/results/2026/11-28/m50-temperature-transfer-verification.json)

With first-sample alignment before 3.0 V, a shared temperature
term cuts the largest LG M50 residual from 14.147 to 8.257 mV
within a ±5 mV/K coefficient allowance. With last-sample
alignment the smallest free-coefficient residual still exceeds
23 mV on either modeled temperature channel.
[Study](successors/m50-temperature-voltage-envelope-v1.0.1/README.md) ·
[Findings](docs/results/2026/11-28/m50-temperature-voltage-envelope-findings.md) ·
[Verification](docs/results/2026/11-28/m50-temperature-voltage-envelope-verification.json)

The four-current LG M50 discharge curves require 94.41–115.12 mV of
uniform residual under first-sample charge alignment and 16.58–23.83 mV
under last-sample alignment, even when effective resistance varies with
charge. A constant resistance under last-sample alignment needs
71.50–74.77 mV.
[Study](successors/m50-affine-current-envelope-v1/README.md) ·
[Findings](docs/results/2026/11-28/m50-affine-current-envelope-findings.md) ·
[Verification](docs/results/2026/11-28/m50-affine-current-envelope-verification.json)

All ten archived Yuan and Stein runs keep a positive nominal terminal
work deficit on every shifted window of matched charge. With ±5 mV
per branch, two runs admit ties and every window at least 1.208 µAh
wide retains a strictly positive deficit across the cohort.
[Study](successors/yuan-gitt-shifted-work-v1/README.md) ·
[Findings](docs/results/2026/11-28/yuan-gitt-shifted-work-findings.md) ·
[Verification](docs/results/2026/11-28/yuan-gitt-shifted-work-verification.json)

In the same ten Yuan and Stein runs, changing the reference from
30 minutes to each campaign's native rest end reverses the
between-campaign residual in 15 of 20 matched-depth comparisons.
All 40 terminal work gaps remain exact and unchanged.
[Study](successors/yuan-gitt-rest-work-split-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-rest-work-split-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-rest-work-split-verification.json)

All ten Yuan and Stein runs have a terminal work deficit at every
positive matched depth. The campaign ordering reverses in all five
types as depth varies. With independent ±5 mV offsets per branch,
neither campaign has a guaranteed smaller deficit at any depth.
[Study](successors/yuan-gitt-work-depth-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-work-depth-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-work-depth-verification.json)

In the three-hour 2016griafus archive, the whole-branch work ratio
is 100.492% on unequal charge totals. It is 99.057% on the matched
23.373 mAh window. Across the five types, matching the full common
charge leaves between-campaign gaps of 0.068–0.319 percentage points.
[Study](successors/yuan-gitt-terminal-work-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-terminal-work-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-terminal-work-verification.json)

One shared charge shift and voltage bias bring the two GITT branches
within 10 mV for three of five cell types. Even with separate shifts
and biases, type 1454 needs 15.96 mV on charge and 10.50 mV on discharge.
[Study](successors/yuan-gitt-voltage-bias-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-voltage-bias-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-voltage-bias-verification.json)

At matched recorded throughput, the separate Yuan and Stein
campaigns differ by more than 10 mV at 30 minutes in 42 of 192
comparisons. A common charge offset of up to one pulse still leaves
more than 10 mV in both directions for type 1454.
[Study](successors/yuan-gitt-campaign-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-campaign-transfer-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-campaign-transfer-verification.json)

In the Yuan and Stein GITT archive, 12 of 100 discharging rests
remain more than 10 mV from their three-hour value at 30 minutes,
including eight after full one-hour pulses. All 100 charging
rests stay within 10 mV from 30 minutes onward.
[Study](successors/yuan-gitt-rest-delay-v1/README.md) ·
[Findings](docs/results/2026/11-27/yuan-gitt-rest-delay-findings.md) ·
[Verification](docs/results/2026/11-27/yuan-gitt-rest-delay-verification.json)

Even across all admissible rest curves and training charge alignments,
Warwick cell 02 needs ±10.25 mV at the ±1.05 mV training allowance.
Meeting the ±9.45 mV test reference requires a ±1.85 mV training allowance.
[Study](successors/m50-admissible-rest-curves-v1/README.md) ·
[Findings](docs/results/2026/11-27/m50-admissible-rest-curves-findings.md) ·
[Verification](docs/results/2026/11-27/m50-admissible-rest-curves-verification.json)

Fixed 60 s and 180 s rest curves trained on two cells meet the inherited
±9.45 mV allowance in two of three Warwick cell holdouts. Cell 02 needs
about ±12.35 mV with the starting offsets inferred under the inherited cap.
[Study](successors/m50-fixed-curve-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-27/m50-fixed-curve-transfer-findings.md) ·
[Verification](docs/results/2026/11-27/m50-fixed-curve-transfer-verification.json)

The three Warwick LG M50 cells each fit inside the earlier ±9.45 mV GITT
allowance. Across all twelve discharges, equal starting charge requires
±18.45 mV. Allowing the earlier 25.790063 mAh starting spread gives a
joint minimum of ±1.05 mV.
[Study](successors/m50-rest-alignment-v1/README.md) ·
[Findings](docs/results/2026/11-27/m50-rest-alignment-findings.md) ·
[Verification](docs/results/2026/11-27/m50-rest-alignment-verification.json)

The five GITT discharge traces need a ±9.45 mV allowance to share 60 s and
180 s finite-rest voltage curves at the registered droop cap. The threshold
already holds before the final pulse. Starting-charge offsets span up to
25.790063 mAh with all 380 landmarks included.
[Study](successors/gitt-rest-voltage-threshold-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-rest-voltage-threshold-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-rest-voltage-threshold-verification.json)

The 60 s and 180 s finite-rest GITT voltages jointly allow
at most 25.80725 mAh of relative starting-charge span at
±10 mV. The smallest span required by the local-cap slope
model at its reference is about 202.040 mAh.
[Study](successors/gitt-rest-voltage-alignment-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-rest-voltage-alignment-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-rest-voltage-alignment-verification.json)

With a 12.5 mAh relative starting-charge span, the flexible
local-cap GITT fit needs 46.2331% of the endpoint-bounded current
integral radius at 2.25 times its reference. It remains excluded at
twice the reference even with the full radius.
[Study](successors/gitt-current-width-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-current-width-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-current-width-verification.json)

With one intersample current path per GITT file, the
flexible uncapped model fits at its within-file reference
with zero initial charge spread. Local decline caps need
213.874 mAh at their reference, or 2.008869 times the
reference when the spread is capped at 12.5 mAh.
[Study](successors/gitt-joint-current-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-joint-current-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-joint-current-verification.json)

The flexible uncapped GITT model fits all 39 selected windows
at the within-file slope-variation reference with 5.047 mAh
of relative starting-charge spread. With local caps, the
intersample lower bound is about 19.618 mAh. At a 12.5 mAh span the
trapezoidal local-cap fit needs 3.144 times its reference.
[Study](successors/gitt-charge-offset-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-charge-offset-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-charge-offset-verification.json)

A common surface threshold of about 26.953 °C guarantees
detection on all 252 resolved hot columns at a 31 °C core
reference in Warwick's Figure 17. It allows alarms on 89
resolved cool columns. Requiring guaranteed cool silence
limits guaranteed hot detection to 184 columns.
[Study](successors/warwick-core-surface-v1/surface-alarm-v1/README.md) ·
[Findings](docs/results/2026/11-27/warwick-surface-alarm-findings.md) ·
[Verification](docs/results/2026/11-27/warwick-surface-alarm-verification.json)

The published Warwick plot resolves a core-above and surface-below
30 °C in 14 displayed cycles of one cell under the picture bounds.
Including ±0.25 K per channel leaves that crossing unresolved.
At 31 °C the same sensitivity retains 12 cycles in the exploratory
threshold comparison.
[Study](successors/warwick-core-surface-v1/README.md) ·
[Findings](docs/results/2026/11-27/warwick-core-surface-findings.md) ·
[Verification](docs/results/2026/11-27/warwick-core-surface-verification.json)

The single-state thermal model is excluded on 18 of 108
Stanford traces at ±0.25 K per surface reading. These occur
only at 2C and 3C in NCA and NMC. At ±0.50 K all 108 traces
have a fitting trajectory over the first four minutes.
[Findings](docs/results/2026/12-03/stanford-thermal-minimax-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-minimax-verification.json)

The 36 recovered Stanford 2C traces expand the common-rate
frontier. At 5 °C and 60 s, the six LG specimens reach
498.24 W/kg with a 5 K surface-rise limit. The 300 W/kg
minimum rise allowance falls from 5.22437 to 2.72726 K.
[Study](successors/stanford-intermediate-rate-v1/README.md) ·
[Findings](docs/results/2026/11-27/stanford-intermediate-rate-findings.md) ·
[Verification](docs/results/2026/11-27/stanford-intermediate-rate-verification.json)

At 5 °C, the six LG specimens sustain up to 259.09 W/kg for 60 s
under one common measured rate and a 5 K surface-rise allowance.
The 300 W/kg target needs a 5.22437 K allowance under adverse
reading errors. The continuous frontier distinguishes common-rate
limits from switching the rate between specimens.
[Study](successors/stanford-electrothermal-frontier-v1/README.md) ·
[Findings](docs/results/2026/11-27/stanford-electrothermal-frontier-findings.md) ·
[Verification](docs/results/2026/11-27/stanford-electrothermal-frontier-verification.json)

At 5 °C and 300 W/kg, all six LG specimens guarantee 60 s with
electrical limits alone. Five guarantee it with a 5 K surface-rise
budget and two with 2 K. At 25 °C, all six LG and all six Panasonic
specimens clear 60 s at 5 K. Zero do at 2 K.
[Study](successors/stanford-electrothermal-prefix-v1/README.md) ·
[Findings](docs/results/2026/11-27/stanford-electrothermal-prefix-findings.md) ·
[Verification](docs/results/2026/11-27/stanford-electrothermal-prefix-verification.json)

At 5 °C and 300 W/kg, six of six LG cells sustain both the power and
3.0 V thresholds for a positive interval under modeled ±25 mV voltage
offsets. Five Panasonic and two A123 cells do so. Energy ranges overlap
at 300 W/kg. LG has a certified lead over A123 throughout 325–700 W/kg
at both temperatures.
[Study](successors/stanford-power-floor-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-power-floor-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-power-floor-verification.json)

With readings every 0.5 s and a 1 s response, the minimum common
threshold rises from 3.040 to 3.049 V on 67 eligible Stanford traces.
A 2 s read period can miss the first floor touch before any read.
[Study](successors/stanford-switch-cadence-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-switch-cadence-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-switch-cadence-verification.json)

Five Stanford traces at 5 °C and labeled 3C start below the 3.0 V
floor. In the 67 in-domain traces, a modeled 1 s delay takes a 3.040 V
common threshold with ±25 mV bias. At 5 s, two deadlines pass even
if the command is issued at the first recorded sample.
[Study](successors/stanford-switch-latency-v1.0.1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-switch-latency-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-switch-latency-verification.json)

With ±25 mV per readout and 0.10 V per bypassed cell, the mean
guaranteed extra work is 2.508 Wh at 12 V and 1.078 Wh at 15 V.
The previous lower enclosure is already sharp in 282 of 288 arms.
The six remaining infima rise slightly and are approached as limits.
[Study](successors/stanford-bypass-minimum-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-bypass-minimum-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-bypass-minimum-verification.json)

With ±25 mV readout bias and 0.10 V per bypassed cell, the mean
sharp upper bound on recovered work is 8.195 Wh at 12 V and
6.369 Wh at 15 V. Each is 0.745 Wh below the prior upper envelope.
All 288 registered cases attain their own upper bound.
[Study](successors/stanford-bypass-work-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-bypass-work-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-bypass-work-verification.json)

Exact first-cut analysis resolves all 62 indeterminate guarded
bypass results as bias-dependent. In the 25 °C, labeled 3C NCA
case, four simultaneous cutoffs can leave the bus at 5.826 V
with the modeled bypass drop, preventing any gain at 12 V.
[Study](successors/stanford-bypass-headroom-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-bypass-headroom-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-bypass-headroom-verification.json)

With independent ±25 mV cell readout errors and a matched guard,
bypass gain remains guaranteed in 10 of 12 reconstructed strings
at 12 V and three at 15 V. At 18 V all gain is still exactly zero.
[Study](successors/stanford-bypass-guard-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-bypass-guard-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-bypass-guard-verification.json)

At a 3.0 V cell cutoff, ideal permanent bypass recovers work in
11 of 12 reconstructed series strings with a 12 V output floor.
Mean recovery is 4.794 Wh. At 18 V, none recovers work.
[Study](successors/stanford-series-bypass-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-series-bypass-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-series-bypass-verification.json)

Updating the Stanford 3C forecast with a surface reading at 60 seconds
reduces four-minute MAE from 5.186 to 0.933 K. The 5 °C LFP group
worsens. All twelve LFP traces exceed the nominal endpoint range for
any passive cooling constant with a fixed source term. Allowing ±0.25 K
independent error at each reading removes those exclusions.
[Study](successors/stanford-thermal-anchor-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-thermal-anchor-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-thermal-anchor-verification.json)

After calibrating on Stanford 1C traces, quadratic current scaling
lowers four-minute 3C temperature MAE from 6.791 to 5.186 K overall.
The cold NMC group worsens from 5.573 to 16.423 K, so the comparison
fails the registered criterion of improvement in every group.
[Study](successors/stanford-thermal-scaling-v1/README.md) ·
[Findings](docs/results/2026/11-26/stanford-thermal-scaling-findings.md) ·
[Verification](docs/results/2026/11-26/stanford-thermal-scaling-verification.json)

In six-cell strings reconstructed from separate Stanford discharges, an
18 V total-voltage rule trips after the first 3.0 V cell cutoff in all
12 model-condition cases. Stranded work at the first-cell trip ranges
from 1.932 to 19.451 Wh. The lowest individual voltage observed through
the total trip is 2.591 V.
[Study](successors/stanford-series-cutoff-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-series-cutoff-findings.md) ·
[Audit v1.0.1](successors/stanford-series-cutoff-v1/audit-deviation-v1.0.1.md) ·
[Verification](docs/results/2026/11-25/stanford-series-cutoff-verification.json)

In the Stanford crossed-condition discharge archive, independent
±25 mV offsets preserve overestimation in the same 16 of 18 cells
from 2.700 through 3.029 V. The count falls to 14 in the registered
2.900–3.100 V band. All twelve NCA and NMC cells retain the positive
sign throughout 2.700–3.200 V.
[Study](successors/stanford-interaction-map-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-interaction-map-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-interaction-map-verification.json)

A shared ±25 mV cutoff offset retains all-pair overestimation above
2.939 V at 0 °C and 2.958 V at 10 °C in the Warwick LG M50 campaign.
Independent offsets leave no certified common-sign bin. At 10 °C, allowing
repeat choice as well admits both signs in every pair at every cutoff
from 2.7 to 3.2 V.
[Study](successors/warwick-cutoff-map-v1/README.md) ·
[Findings](docs/results/2026/11-25/warwick-cutoff-map-findings.md) ·
[Verification](docs/results/2026/11-25/warwick-cutoff-map-verification.json)

In the independent Warwick LG M50 campaign, transferring 1C cold
retention to 2C cells overestimates energy by 0.722 Wh on average
at 0 °C and 3.0 V. Charge reach accounts for 0.707 Wh. At 2.7 V
the nominal error reverses in every pairing. At 3.0 V only three
of 16 first-cycle errors remain positive with independent ±25 mV offsets.
[Study](successors/warwick-temperature-rate-v1.0.1/README.md) ·
[Findings](docs/results/2026/11-25/warwick-temperature-rate-findings.md) ·
[Verification](docs/results/2026/11-25/warwick-temperature-rate-verification.json)

At 3.0 V, reaching the cutoff with less extracted charge accounts
for the larger share in all 12 combined-condition energy overestimates
with positive extracted charge in every condition.
The result holds in 11 of those cells across modeled ±25 mV offsets.
The compared mean voltage is still overestimated on a shared charge
prefix in 11 of 13 eligible cells.
[Study](successors/stanford-interaction-attribution-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-interaction-attribution-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-interaction-attribution-verification.json)

At 5 °C, labeled 3C and a 3.0 V cutoff, the same-model interaction
correction lowers pooled energy MAE from 1.474 to 1.365 Wh.
It slightly worsens the Panasonic model, so the primary criterion
fails. Other-model transfer gives 1.272 Wh. Both corrections
increase pooled MAE at 3.2 V.
[Study](successors/stanford-temperature-rate-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-temperature-rate-transfer-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-temperature-rate-transfer-verification.json)

At the combined 5 °C and labeled 3C condition, multiplying separate
cold and rate retention factors overestimates energy to 3.0 V in
17 of 18 cells. The overestimate persists in 16 cases under independent
modeled ±25 mV cutoff offsets.
[Study](successors/stanford-temperature-rate-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-temperature-rate-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-temperature-rate-verification.json)

At a 3.2 V cutoff and 7.5 A, transferring a voltage correction from
two other LG M50 cells lowers mean absolute delivered-energy error
from 0.821 to 0.029 Wh. Each evaluated cell supplies anchor curves at
0.5 and 5 A, with its 7.5 A discharge reserved for scoring.
[Study](successors/m50-rate-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-25/m50-rate-transfer-findings.md) ·
[Verification](docs/results/2026/11-25/m50-rate-transfer-verification.json)

In the LG M50 records, the bottom fifth of matched charge accounts for
17.0–17.5% of the additional terminal gap at 5 A versus 0.5 A in all
three cells and both endpoint alignments. Every fifth contributes, and
the increase is largest in the second fifth.
[Study](successors/m50-throughput-gap-v1/README.md) ·
[Findings](docs/results/2026/11-25/m50-throughput-gap-findings.md) ·
[Verification](docs/results/2026/11-25/m50-throughput-gap-verification.json)

At the 3.0 V cutoff, the energy beyond the shared extracted-charge
interval accounts for 92.7% of the mean loss across 72 paired
condition changes. It dominates all 70 positive losses at the
nominal cutoff and 65 comparisons under modeled ±25 mV offsets.
[Study](successors/stanford-matched-charge-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-matched-charge-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-matched-charge-verification.json)

Across 2.7–3.2 V at 5 °C and labeled 1C, the median Panasonic
lead near 3.2 V becomes indeterminate with modeled ±10 mV cutoff
offsets. At 25 °C and labeled 1C, every Panasonic and LG cell
retains a margin above 10% over every A123 cell throughout the
interval at ±25 mV, in Wh per listed kg.
[Study](successors/stanford-cutoff-atlas-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-cutoff-atlas-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-cutoff-atlas-verification.json)

From the first ten minutes of post-discharge rest, a correction from
other LG M50 cells at the same preceding current forecasts the two-hour
voltage with 2.758 mV mean absolute error. Eleven of twelve forecasts
fall within 5 mV. The voltage still rises by 17.35–46.79 mV over the
last hour of each recorded rest.
[Study](successors/m50-rest-forecast-v1/README.md) ·
[Findings](docs/results/2026/11-25/m50-rest-forecast-findings.md) ·
[Verification](docs/results/2026/11-25/m50-rest-forecast-verification.json)

In nine LG M50 discharge–recharge sequences, recovered terminal energy
fell from 95.45–95.51% of recharge energy at 0.5 A to 90.38–90.65% at 5 A.
The lower discharge voltage explains the trend in the recorded charge
and voltage factors. The three 7.5 A discharges have no observed return.
[Study](successors/m50-energy-recovery-v1/README.md) ·
[Findings](docs/results/2026/11-25/m50-energy-recovery-findings.md) ·
[Verification](docs/results/2026/11-25/m50-energy-recovery-verification.json)

At matched 5 A, the three published Chen LG M50 discharges delivered
14.49–14.63 Wh through 3.2 V against 10.35–14.10 Wh across the six
Stanford LG M50 discharges. Scaling the Stanford estimate by the
target's measured energy to 2.7 V lowered mean absolute error
from 1.157 to 0.516 Wh. Two of three retention intervals remained
above the Stanford envelope.
[Frozen study](successors/m50-lab-transfer-v1/README.md) ·
[Findings](docs/results/2026/11-25/m50-lab-transfer-findings.md) ·
[Verification](docs/results/2026/11-25/m50-lab-transfer-verification.json)

Across 72 Stanford cell discharges, moving the comparison threshold from
2.7 to 3.2 V reduced the A123 model's median delivered Wh/kg by 98.3–100%
across four temperature and rate combinations. At 5 °C and labeled 1C,
the Panasonic and LG median order reversed between 3.0 and 3.2 V.
Their six-cell ranges overlapped at both thresholds.
[Frozen study](successors/stanford-discharge-energy-v1/README.md) ·
[Findings](docs/results/2026/11-25/stanford-discharge-energy-findings.md) ·
[Verification](docs/results/2026/11-25/stanford-discharge-energy-verification.json)

Adding an extracted-charge term raises the best nominal 1 A timing
count from 25 to 29 of 277. At nominal 2 A, the transferred fit
scores 8 of 72 versus 14 for the scalar transfer. The retrospective
ceiling remains 16 of 72 across both model families.
[Study and proof](successors/nasa-cutoff-throughput-v1.1.0/README.md) ·
[Findings](docs/results/2026/11-25/nasa-cutoff-throughput-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-cutoff-throughput-verification.json)

Choosing a cutoff gain for timing at nominal 1 A puts 14 of 72
crossings within one minute at nominal 2 A on the monotone Rint
shape. The best common gain selected with the 2 A outcomes reaches
16. Gains selected separately by cell reach at most 22.
[Study](successors/nasa-cutoff-gain-window-v1/README.md) ·
[Findings](docs/results/2026/11-25/nasa-cutoff-gain-window-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-cutoff-gain-window-verification.json)

On four withheld NASA cells at 4°C and nominal 2 A, the cutoff
gain learned at nominal 1 A recovers 70 of 72 measured crossings
with the monotone one-RC shape. Only two are within one minute.
The best timing count across the fixed arms is 10 of 72.
[Study](successors/nasa-cutoff-holdout-v1/README.md) ·
[Findings](docs/results/2026/11-25/nasa-cutoff-holdout-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-cutoff-holdout-verification.json)

At 4°C, calibrating frozen voltage shapes to the 2.7 V cutoff on
other cells recovers up to 207 of 277 observed crossings. The best
one-minute count is 23. In the pulsed group, full-curve calibration
gives the monotone one-RC model 51 of 112 crossings within one minute.
[Study](successors/nasa-cutoff-calibration-v1/README.md) ·
[Findings](docs/results/2026/11-25/nasa-cutoff-calibration-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-cutoff-calibration-verification.json)

The NASA cutoff study finds observed 2.7 V crossings in 389 of
400 discharges. Only the monotone one-RC model predicts any,
with 22 in the pulsed cohort and zero in the cold constant-current
cohort. At higher diagnostic thresholds, stop-time error dominates
the energy comparison on the subset where all models cross.
[Study](successors/nasa-cutoff-energy-v1/README.md) ·
[Findings](docs/results/2026/11-25/nasa-cutoff-energy-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-cutoff-energy-verification.json)

The NASA current-dependence study holds cooling times fixed across
400 archived discharges. A magnitude-linear input trained on the
4°C constant-current cells lowers average cell RMSE on the 24°C
pulsed cells from 15.856 to 2.086 K. The nonnegative two-term fit
keeps the squared-only response on the cold training records.
[Study](successors/nasa-current-law-v1/README.md) ·
[Findings](docs/results/2026/11-25/nasa-current-law-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-current-law-verification.json)

The [NASA temperature-transfer study](successors/nasa-thermal-transfer-v1/README.md)
uses 400 discharges from eight cells. The heating-and-loss model
beats persistence with same-condition calibration in every cell.
Calibration at 4°C constant current on the 24°C pulsed targets
raises mean cell-level RMSE from 1.885 to 15.856 K.
[Findings](docs/results/2026/11-25/nasa-thermal-transfer-findings.md) ·
[Verification](docs/results/2026/11-25/nasa-thermal-transfer-verification.json)

Pooling matched GITT pulse ordinals across rest labels admits a
common voltage slope in 55 of 63 comparisons without a peak
decline cap, 43 with transferred caps and zero with local
caps. All eight uncapped exclusions have charge-spread brackets
that cross half the nominal pulse step.
[Study](successors/gitt-rest-pooling-v1/README.md) ·
[Findings](docs/results/2026/11-27/gitt-rest-pooling-findings.md) ·
[Verification](docs/results/2026/11-27/gitt-rest-pooling-verification.json)

The [GITT rate-transfer study](successors/gitt-rate-transfer-v1/README.md)
learns a decline-rate cap from the other records. It admits 206 of 219
fits on the held-out records. At a 0.5 mV residual, the common-history
median slope width is 801.963 µV/√s with the transferred cap and
2.393 µV/√s when the cap is fitted to the same compatible windows.
[Findings](docs/results/2026/11-25/gitt-rate-transfer-findings.md) ·
[Verification](docs/results/2026/11-25/gitt-rate-transfer-verification.json)

The [GITT slope-range successor](successors/gitt-slope-range-v1/README.md)
encloses 438 shared voltage-slope intervals across the 73 original
decisions. All 219 ranges widen when the fitted peak-rate cap is removed.
At the 0.5 mV residual, letting a common history amplitude vary from zero
to twice the target gives median widths of 2.383 µV/√s with the cap
and 1,013.510 µV/√s without it.
[Findings](docs/results/2026/11-25/gitt-slope-range-findings.md) ·
[Verification](docs/results/2026/11-25/gitt-slope-range-verification.json)

The [variable-rate GITT successor](successors/gitt-monotone-drift-v1.0.1/README.md)
gives a shared pulse–rest slope for all 11 remaining 0.5 mV decisions
in both original midpoint history settings. The full study certifies
219 minimum peak-rate brackets across 73 earlier decisions.
[Findings](docs/results/2026/11-25/gitt-monotone-drift-findings.md) ·
[Verification](docs/results/2026/11-25/gitt-monotone-drift-verification.json)

The [GITT voltage-decline successor](successors/gitt-voltage-drift-v1/README.md)
finds a shared pulse–rest diffusion slope with an added discharge-only
trend for all 25 prior exclusions at 1 mV. The finite witnesses add
0.977–5.812 mV of decline over 20 seconds. At 0.5 mV, 11 decisions
still lack a fit in the two tested midpoint history settings.
[Findings](docs/results/2026/11-25/gitt-voltage-drift-findings.md) ·
[Verification](docs/results/2026/11-25/gitt-voltage-drift-verification.json)

The [GITT history successor](successors/gitt-history-v1/README.md)
retests the shared-slope model with a separate nonnegative tail from
each earlier pulse. Of the 50 prior 10–60 s mismatches at 1 mV, 14
admit a shared fit with memory, 25 remain excluded even without an
amplitude cap, and 11 remain unresolved.
[Findings](docs/results/2026/11-24/gitt-history-findings.md) ·
[Verification](docs/results/2026/11-24/gitt-history-verification.json)

The [GITT pulse–relaxation successor](successors/gitt-shared-slope-v1/README.md)
tests one signed root-time slope across the loaded and resting voltage
branches. At 1 mV, 63 of 180 paired windows with 10–60 s of rest are
excluded for all sampled-gap clock choices. Fifty of those still admit
separate fits to both branches. [Findings](docs/results/2026/11-24/gitt-shared-slope-findings.md)
· [Verification](docs/results/2026/11-24/gitt-shared-slope-verification.json)

The [GITT active-pulse successor](successors/gitt-pulse-v1/README.md)
verifies voltage fits across the unknown sample onset. At 1 mV, the
root-time fit is compatible with 30 of 185 full pulses and 170 of 180
windows from 10 to 30 seconds. All five initial onset absences remain.
[Findings](docs/results/2026/11-24/gitt-pulse-findings.md) ·
[Verification](SOURCES.md#gitt-pulse-verification)

The [coexistence bracket successor](successors/coexistence-brackets-v1/README.md)
tightens both endpoints of all 20 interval-valued thresholds and resolves 12
more grid comparisons. Ten states have unique uniform global minima and two
have lower-energy competitors despite strict local uniform minima.
[Findings](docs/results/2026/11-24/coexistence-brackets-findings.md) ·
[Verification](SOURCES.md#coexistence-brackets-verification)

The [off-half global successor](successors/off-half-global-v1.0.1/README.md)
closes the 36 remaining uniqueness questions at unequal mean. The critical
stiffness is exactly the linear boundary and uniform is unique at equality.
Four formerly unresolved grid states gain a global certificate. The earlier
20 coexistence thresholds still have interval-valued locations.
[Findings](docs/results/2026/11-24/off-half-global-findings.md) ·
[Verification](SOURCES.md#off-half-global-verification)

The [off-half coexistence successor](successors/off-half-coexistence-v1/README.md)
proves that 20 of the 56 previously bounded off-half views have at least
three global minimizers at critical stiffness. The uniform field ties
with at least one reflected pair of monotone profiles, separated from
uniform by explicit composition bounds. Two new ramps establish a
positive critical lower bound at interaction 2.01 and means 0.45 and
0.55. [Findings](docs/results/2026/11-24/off-half-coexistence-findings.md) ·
[Verification](SOURCES.md#off-half-coexistence-verification)

The half-mean global equilibrium successor resolves the four finite-profile
gaps and 15 grid roles left by the reflection bound. Every positive stiffness
at mean composition one half now has a class of global minimizers. The
fundamental-to-global energy gap of all 67 accepted finite period jobs is
zero. Unequal mean, calibrated material parameters and physical kinetics
remain open. [Proof](successors/half-mean-global-v1/README.md) ·
[Findings](docs/results/2026/11-24/half-mean-global-findings.md)

The [projection-deficit successor](successors/projection-defect-v1/README.md)
now bounds the four below-gate finite fundamentals' possible energy gap above
the unrestricted minimum. Its
[findings](docs/results/2026/11-22/projection-defect-findings.md) give upper
values around 1.55e-7 to 3.24e-6 in the unchanged dimensionless functional,
with zero lower gaps. An exact scaled-stiffness identity explains the sharp
reflection penalty; positive penalty bounds do not prove non-global branches.
All 48 finite profiles, 19 legacy controls, 12 infinite limits and 23 absences
remain. Both runtime replays and separate reconstructions pass. The
[owner receipt](SOURCES.md#projection-defect-verification)
records preservation. The exact four global statuses, kinetic stability,
physical gradient calibration and battery/pack implications remain open.

The [finite-scale successor](successors/finite-scale-v1/README.md) now encloses
all 48 finite-wall spatial scales and unit-domain quantile widths, with 19
legacy period controls and 12 separately retained infinite limits. Its
[findings](docs/results/2026/11-22/finite-scale-findings.md) apply the accepted
reflection theorem to certify 44 global mean-half minima; four remain below
that theorem's gate. Both full runtime replays and independent audits pass.
The [owner receipt](SOURCES.md#finite-scale-verification)
records every whole-cell bound and preservation check. Physical length,
kinetic stability and the remaining global/off-half phase map stay open.

The [finite-interface successor](successors/finite-wall-v1/README.md) now
quantifies how finite Neumann stationary widths differ from the infinite-line
wall. Its [findings](docs/results/2026/11-22/finite-wall-findings.md) retain
48 finite profiles, 12 exact wall limits and all 126 old quantile roles.
Every finite normalized width is strictly larger; the highest authored depth
group reaches about 1.94 times the wall width. Only 15 old quantile roles
actually cross both chosen bulk levels. Both complete runtime replays and
independent audits pass. That successor leaves period/stiffness implicit;
the finite-scale successor above now encloses them. Physical width and
global minimality outside the old reflection band remain open. The
[owner receipt](SOURCES.md#finite-wall-verification)
records preservation and the exact proof boundary.

The [stationary-interface successor](successors/interface-profile-v1/README.md)
now characterizes the infinite-line equilibrium wall for all four accepted
regular-solution potentials. Its [findings](docs/results/2026/11-22/interface-profile-findings.md)
give 12 certified quantile widths and 28 implicit level positions, with both
complete runtime replays and independent audits passing. Width and relative
wall energy scale with sqrt(b) for positive b; pure phases occur only at
infinite coordinate. This global wall minimum belongs to the infinite-line
connection class. Finite-domain Neumann minimizers, physical length and energy
calibration, material ranking and native pack admission remain open.

The [sensor-affinity successor](successors/sensor-affinity-v1/README.md)
now gives exact global affine-fit residuals for all 357,830 paired thermal
sensor-voltage rows. Its [findings](docs/results/2026/11-21/sensor-affinity-findings.md)
place the five optima at 0.1804–0.2152 mV, exceeding every authored budget up to
0.1 mV. Both full runtime replays and primal/dual audits pass. This is literal
finite-data compatibility, without sensor-error calibration, cause attribution,
heat/entropy inference, electrical clock registration or native pack admission.

The [complete thermal-source intake](successors/gitt-thermal-intake-v1.0.1/README.md)
now verifies the entire published NMC ZIP and admits all357,830raw sensor-voltage
rows alongside the unchanged176,320electrical rows. Only literal time zero
coincides in each file pair;106electrical rows in the32minute record lie beyond
the thermal span. The [findings](docs/results/2026/11-21/gitt-thermal-findings.md)
retain DNS failures and the original memo-budget refusal. Calibration,physical
clock synchronization,heat/entropy inference and native pack admission remain open.

The [complete GITT spectrum study](successors/gitt-spectrum-v1/README.md)
now resolves all190recorded rests at the authored1mVbudget:185finite positive-
spectrum witnesses and five exclusions valid for every positive relaxation
rate. Its [findings](docs/results/2026/11-21/gitt-spectrum-findings.md) preserve
the first185/five-unresolved matrix and a separate all-rate continuation.
All176,320source rows and1520orientation/budget roles remain. These are
conditional source-model statements,without physicalRC,diffusion,equilibrium,
calibrated metrology,chemistry ranking or native/pack admission.

The [complete GITT rest-shape study](successors/gitt-shape-v1/README.md) now
uses all 190 recorded NMC rests. Exact minimum uniform shape errors in the
authored recovery orientation are approximately 0.2263–0.4340 mV: every rest
is excluded at 0.1 mV, while that shape-only test leaves realization unresolved
at 1 mV. The spectrum successor above resolves those roles.
Its [findings](docs/results/2026/11-21/gitt-shape-findings.md) retain 380 shape
certificates and 3,504,840 exact local spectral decisions, with zero additional
run/budget exclusions from that local gate. Neither these authored tolerances
nor compatible shapes establish physical sensor uncertainty, RC parameters,
diffusion, equilibrium, chemistry rankings or native/pack admission.

The [reflection-minimum successor](successors/reflection-minimum-v1/README.md)
now certifies all19accepted symmetric stationary fundamentals as global minima,
up to reflection,at their exact source branch stiffnesses. Its
[findings](docs/results/2026/11-21/reflection-minimum-findings.md) retain42cards,
126slots and all1470source labels. A global reflection inequality closes the
gap between stationarity and minimality in a stated mean-half stiffness band.
Fifteen below-gate grid shapes and all56off-half critical intervals remain
open;the six older numerical energy signs remain indeterminate. No physical
material/gradient calibration,kinetics,voltage or battery gain follows.

The [complete GITT electrical recovery](successors/gitt-recovery-v1/README.md)
now admits all five source members through the unchanged data-only reader.
Its [findings](docs/results/2026/11-21/gitt-recovery-findings.md) preserve176,320
source rows and760recorded pairs. In all190rest runs, the60srecorded ratio
exceeds the first-rest ratio; the paired median increase is about0.03752ohm.
These are finite-delay diagnostics, with no physicalR0,RCfit,chemistry ranking
or native admission. The original acquisition/preparation refusal remains.

The [surface-energy successor](successors/surface-energy-v1/README.md) now
encloses the sharp small-gradient interface coefficient for four interactions
and all60interior coexistence means. Its
[findings](docs/results/2026/11-21/surface-energy-findings.md) retain180finite-b
all-field energy brackets with positive lowers and tighter constructive uppers.
All147views/1470old labels remain. These are dimensionless energy bounds;
stationary optimizers,physical interface calibration and the full phase map
remain open.

The [conditional rate-profile successor](successors/mode-rate-profile-v1/README.md)
now covers all 68 new normalized modes at 1 mV: 54 bounded intervals, eight fast
unbounded rays, five slow unbounded rays and one all-positive-rate family. Its
[findings](docs/results/2026/11-20/mode-rate-profile-findings.md) retain 121 finite
boundary brackets and 325 full-point endpoint cards. Eleven modes with mass at
least 1 mV have an unbounded direction. Each profile varies one normalized mode;
original amplitude and asymptote change. No physical RC identification or
simultaneous parameter box follows. Earlier proofs and outcomes remain frozen.

The [endpoint-normalized successor](successors/normalized-spectrum-v1/README.md)
now resolves all ten previously open whole-trace1mVroles: nine finite positive-
spectrum witnesses and one exact boundary nonattainment exclusion. Its
[findings](docs/results/2026/11-20/normalized-spectrum-findings.md) retain all18
roles,12,969new prediction intervals and16,480continuous rate cells. Seven repair
gaps remain open;global minimax optimality and floating-discovery replay are
not claimed. No physical RC,equilibrium,calibrated error or native admission follows.

The [source-workbook successor](successors/lfp-workbook-v1/README.md) now
recovers the exact466,798byte XLSX and reads its303Header cells/23merged ranges.
Its [findings](docs/results/2026/11-20/lfp-workbook-findings.md) reconcile all
31,702selected numeric cells with a declared15significant-digit map;21,563
differ as exact decimals,while all18old CSVtrace hashes reproduce unchanged.
Header specifications do not identify the selected measurement range or
calibrated uncertainty. Article-row/filtering correspondence,physical RC,
equilibrium and pack/native admission remain open;older science stays frozen.

The [continuum-dual successor](successors/continuum-dual-v1/README.md) now
repairs all108exposed seed duals into whole-window certificates valid for every
positive finite relaxation rate. Its
[findings](docs/results/2026/11-20/continuum-dual-findings.md) retain49,671rate
cells and13strictly stronger error lower bounds. The incremental budget result
is null:97exclusions remain,55roles have inherited explicit witnesses and ten
retain unresolved realization. Thirty repair gaps remain open. Finite-catalogue
failures do not establish the missing unrestricted-spectrum exclusions.
No physical RCparameter,equilibrium,chemistry or pack conclusion follows.

The [quartet moment successor](successors/quartet-moment-v1/navigation.md)
now tests exact local moment constraints for arbitrary positive spectra.
Its [findings](docs/results/2026/11-20/quartet-moment-findings.md) retain
654,102decisions and a null incremental result:zero additional exclusions
beyond the earlier global shape gate. All238,626candidates remain,including
20,592clock rejections and108empty lag roles. A versioned exact-normalization
correction preserves the first arithmetic-domain refusal. Local closure
compatibility does not establish a finite-tau spectrum or one global curve.

The [intercept-cap successor](successors/intercept-cap-v1/README.md) now tests
necessary asymptote bounds for arbitrary positive-mode sums under four authored
maximum time constants. Its [findings](docs/results/2026/11-20/intercept-cap-findings.md)
retain648 cards:398 refuted(10 beyond the old shape exclusions),187 with an
admitted parent witness and63 unresolved realization questions. Ninety-two
strict-slack parent/budget roles admit an uncapped mathematical family with
unbounded oriented intercept;18 zero-slack roles remain unconstructed. These
are source-bound model implications,without equilibrium,physical RC or pack
identification. All older curves,certificates and negative outcomes remain.

The [positive-exponential successor](successors/positive-spectrum-v1/README.md)
now encloses108full-point7/13mode fits on all18admitted LFPcurves and three
windows. Its [findings](docs/results/2026/11-20/positive-spectrum-findings.md)
retain only2of18full-curve fits within1mV in either fixed catalogue,versus12
passing the broader shape gate;all18last-hour tails fit. Twenty-two paired
errors improve with the larger catalogue,but budget decisions stay unchanged.
All numerical gaps resolve,including23explicit old-shape lower-bound fallbacks.
These are exposed-record finite-dictionary results,without physical RCparameter,
equilibrium or prospective validation. Source metrology remains open.

The [zero-gradient successor](successors/zero-gradient-v1/README.md) now separates
attainment in continuous H1 fields from ideal measurable mixtures. Its
[findings](docs/results/2026/11-20/zero-gradient-findings.md) retain 147 parameter
views: 60 H1 infima are not attained, while 87 have unique uniform global minima.
There are 180 smooth inventory-preserving recovery bounds and a separate quartic
global proof for the singular critical endpoint. The first audit refusal remains;
an [exact-symmetry correction](successors/zero-gradient-v1/audit-correction-v1.0.1/README.md)
passes without changing primary results or tolerances. All older 1,470 state
labels remain unchanged. No physical interface width or finite positive-b phase
map is inferred.

The earlier [GITT sampling preparation](successors/gitt-step-v1/README.md) registers
all five electrical traces of a published NMC candidate, a data-only reader and
explicit sampling rules. Complete body acquisition failed, so measured analysis
was refused there with zero decoded source rows. The new recovery above is a
separate successor. The
[preparation findings](docs/results/2026/11-20/gitt-step-preparation.md) retain
the failures and an authored RC counterexample: unknown switch time permits
different positive R0 values with identical recorded I/V pairs. Local controls
and exact replays establish preparation only; full-source compatibility,
metrology and empirical parameter identification remain open.

The [sixth-order successor](successors/zero-quartic-sixth-v1/README.md)
now resolves local minimality on the interior positive-stiffness zero-quartic
locus. An exact positive-coefficient identity and full-complement estimate give
strict local uniform minima. Its
[findings](docs/results/2026/11-20/zero-quartic-sixth-findings.md) retain eight
inherited algebraic boundary views and 24 positive finite-curve checks.
The zero-stiffness endpoint, global phase map and physical kinetics remain
outside the result. All old classifications and frozen uncertainties remain.

The [marginal fourth-order successor](successors/marginal-quartic-v1/README.md)
now resolves local uniform minimality in all 44 inherited views with positive
first-mode marginal stiffness: 40 are strict local minima and four are not.
Its [findings](docs/results/2026/11-20/marginal-quartic-findings.md) retain 103
views without a positive marginal stiffness and enclose eight continuous
negative-quartic composition bands. Exact smooth witnesses and separate Taylor
checks pass. That original stage leaves zero-quartic loci unresolved; all
1,470 old state labels and global critical intervals remain unchanged. This is dimensionless local
variational theory, with no physical kinetics or battery prediction.

The [continuous-gradient successor](successors/gradient-thresholds-v1/README.md)
now certifies 18 open strict-local/non-global bands across 147 interaction/mean
views and 44,100 endpoint-pair slots. Its
[findings](docs/results/2026/11-19/gradient-thresholds-findings.md) preserve all
1,470 original state labels. The all-field critical stiffness is identified in
87 zero and four positive cases; 56 intervals remain unresolved. The finite
catalog bounds and dimensionless bands do not establish a full phase map,
physical kinetics or battery predictions.

The [asymmetric-endpoint successor](successors/asymmetric-endpoints-v1/README.md)
now excludes two more uniform global minima among the94previously unresolved
states. Its [findings](docs/results/2026/11-19/asymmetric-endpoints-findings.md)
retain all1470source dispositions and search28200endpoint slots on94targets.
Both new witnesses have unequal endpoints;compatible symmetric families have
nonnegative bounds and the others fail inventory. Strict-local/non-global cases increase from16to18;
92global questions remain. This is a finite-catalog variational result,not a
physical phase map,stationary optimizer or battery prediction.

The [cosine-transition comparison](successors/cosine-transition-v1/README.md)
now compares C1 and linear transitions with continuously optimized widths at
the same endpoints and inventory. Its [findings](docs/results/2026/11-19/cosine-transition-findings.md)
retain11760slots:1471eligible minima favor cosine,5109favor linear and5180
have incompatible inventory. No new uniform-state exclusion is found;all1470
classifications remain,including94unresolved global questions. Smoothing is
not a universal energy improvement or a physical interface qualification.

The [explicit-competitor successor](successors/off-half-competitors-v1/README.md)
now combines local curvature with actual lower-energy admissible fields.
Its [findings](docs/results/2026/11-19/off-half-competitors-findings.md) retain
all1,470states:1,072uniform global minima,288unstable uniform exclusions,
16strict local/non-global uniform minima and94unresolved global cases.
All11,760endpoint-family slots remain,including5,180inventory refusals.
Separate integrated-potential and width certificates pass; the local/non-global
result is variational,with no physical barrier,lifetime or battery-hysteresis claim.

The [off-half entropy-support successor](successors/off-half-support-v1/audit-correction-v1.0.1/README.md)
now strengthens global-uniform-minimum certificates on the same 1,470 authored
states. Its [findings](docs/results/2026/11-19/off-half-support-findings.md)
add 64 certificates, bringing the total to 1,072, with 398 still undetermined.
Twenty-two continuous sufficient-region boundaries are enclosed; they are not
exact binodals or evidence of metastability. A versioned logarithm-audit
correction preserves the first refusal and every primary outcome. Separate
arithmetic and exact replays pass; physical chemistry and pack inference stay open.

The [global-energy bound study](successors/global-energy-v1/README.md) now
adds all-field lower bounds and a separately frozen analytic refinement for
the19 stationary fundamentals. Its [findings](docs/results/2026/11-19/global-energy-findings.md)
retain57 block relaxations,9,773,600 Bellman states and57 moment certificates.
All19 lower bounds improve; eight profiles have dimensionless excess-energy
upper bounds below0.000001. Exact global-minimum status stays undetermined.
Independent algorithms and eight exact phase replays pass. Earlier numerical
indeterminacies,measured-data failures and physical calibration limits remain.

The [symmetric stationary-branch study](successors/stationary-branch-v1/README.md)
constructs 19 mean-half fundamental profiles and 57 stationary replication views
from 42 authored amplitude cards. Its [findings](docs/results/2026/11-19/stationary-branch-findings.md)
exclude 38 replicas from global minimality with explicit stretched competitors.
Thirteen fundamental energies are numerically negative; six retain numerical
sign indeterminacy while a separate branch theorem places all 19 below uniform.
Independent logarithmic-potential checks and four exact phase replays pass.
Fundamental global minima, full miscibility maps and physical validation remain
open; earlier models, measurements and outcomes are preserved.

The [higher-order relaxation study](successors/relaxation-differences-v1/README.md)
retains a null result:232,146selected third/fourth divided differences at the
printed source times strengthen none of the54parent error bounds or162budget
decisions. Its [findings](docs/results/2026/11-19/relaxation-differences-findings.md)
retain all18curves and324groups. Separate Newton arithmetic and four exact
phase replays pass. An authored cubic demonstrates why decreasing/convex shape
is insufficient for positive relaxation modes;passing these selected tests
still establishes neither an RC realization nor equilibrium. Prior science
and sources remain unchanged.

The [positive-mode relaxation study](successors/passive-relaxation-v1/README.md)
now computes exact global shape-error minima for all 18 LFP curves and three
windows. Its [findings](docs/results/2026/11-19/passive-relaxation-findings.md)
retain 12 of 18 full records compatible with an authored 1 mV decreasing/convex
gate, versus 18 of 18 last-hour tails. All 54 primal/dual optima and 27 authored
slow-mode examples are independently checked; four exact phase replays pass. This necessary
shape gate establishes neither an RC realization nor equilibrium voltage or
physical error. Source points and every earlier result remain unchanged.

The [closed finite-gradient study](successors/finite-gradient-v1/README.md)
now separates finite-domain spinodal growth, a sufficient global uniform-minimum
proof and explicit finite-amplitude trial energies. Its
[findings](docs/results/2026/11-19/finite-gradient-findings.md) retain 1,470 authored
cases: 152 negative-bulk-curvature cases have no growing mode, while a separate
bound certifies 1,008 unique global uniform minima. All infinite modal tails
and 280 energy trials are checked independently; four exact phase replays pass.
These dimensionless closed-system results identify no physical particle size,
mobility, electrode OCV, finite-domain miscibility gap or pack response.

The [LFP finite-rest study](successors/ocv-relaxation-v1/README.md) now retains
four published CSV files, 18 voltage traces and 25,938 samples. Its
[findings](docs/results/2026/11-19/ocv-relaxation-findings.md) show 1.3–9.6 mV
charge/discharge gaps at matching nominal SOC labels after 24 hours. A 1 mV
stored-suffix criterion first holds at nominal minutes 174–1406, depending on
trace. Seven exact Git blobs, independent arithmetic and four exact phase
replays verify the source-point analysis. The finite endpoint does not establish
equilibrium, intrinsic hysteresis, electrode calibration or pack energy.

The [bulk regular-solution reference](successors/regular-solution-v1/README.md)
now links mixing free energy, phase coexistence and reduced equilibrium voltage.
Its [707-state findings](docs/results/2026/11-19/regular-solution-findings.md)
retain292two-phase states, including76with positive homogeneous curvature.
Reversible shape-work changes have48positive,48negative and156exact-zero
segments. Global convex-envelope arguments and independent arithmetic qualify
this authored bulk model; no physical chemistry, OCV/SOC calibration, hysteresis
or pack-energy prediction is established. Earlier measured-data failures remain.

The [registered new-cell comparison](successors/new-cell-transfer-v1.0.2/README.md)
now executes all four frozen models on B0045–B0048: 288 discharges and 98,076
recorded samples. Its [findings](docs/results/2026/11-19/new-cell-recovery-findings.md)
retain failure of the 10% transfer target and all 48 absolute voltage/energy
diagnostics. Two exact range GETs acquired the original registered package;
the first documentary-name refusal and a pre-numeric versioned correction remain.
Separate Decimal80 checks and four exact replays pass. The new source uses
4°C/1A conditions, unlike the exposed 24°C/pulsed fitting histories. This is
no physical parameter, pack, thermal or lifetime validation; rights/metrology
and independent lot identity remain unresolved.

The [matched-current design](successors/matched-current-design-v1/README.md)
now enumerates 924 authored patterns with equal charge, peak and integral I².
Its [findings](docs/results/2026/11-19/input-design-findings.md) verify 7,392 exact
sensitivity profiles. Slot-end high-first alternation has a null Rp direction
when ohmic and initial-state terms are free; the finite maximin design changes
when the initial state is treated as known. This is input-only mathematical
design, with no measured parameter recovery or hardware experiment. Its original
source-access failure remains; the separate recovery above now evaluates B0045–B0048.

The [RC excitation successor](successors/rc-excitation-v1/README.md) now measures
input-only parameter sensitivity on the same 112 exposed current histories.
Its [findings](docs/results/2026/11-18/rc-excitation-findings.md) show that allowing
unknown initial polarization leaves B0028 only 5.10% of its known-initial
profile sensitivity. A nonnegative minus-ten-percent Rp card changes its model
path by only 0.0704 mV RMS after compensation. All eight profiles and sixteen
signed dispositions remain; ten directions violate a coefficient boundary.
This is model-to-model separation, without observed-voltage fitting, measured
parameter confidence or physical resistance/state identification. Its prospective
source-access failure is historical; the recovery above retains the new transfer failure.

The [continuous oxygen T/P sensitivity](successors/oxygen-metrology-v1/README.md)
now encloses the complete instrument-coordinate rectangles around the two
previously exposed published means. Its
[findings](docs/results/2026/11-18/oxygen-metrology-findings.md)
retain six distinct model boxes and14 original-card views:all six stay outside
the unchanged20% descriptive screen. The model reference is44.09–65.80% below
the published reduced means throughout the assumed boxes. This extends the
former corner checks;it does not reconstruct the original vapor reduction,
establish measurement coverage or identify physical model error.

A [prospective new-cell transfer](successors/new-cell-transfer-v1/README.md)
was registered for B0045–B0048 with the four frozen voltage models.
Its [preparation record](docs/results/2026/11-18/new-cell-transfer-preparation.md)
separates14 authored controls per runtime from empirical evidence: acquisition
was pending after DNS failure and rejected sandbox escalation. The unchanged
preparation record remains; the versioned recovery above now supplies the
first additional-cell scores without refitting or a transfer-benefit claim.

The [monotone charge-trend successor](successors/monotone-charge-v1/README.md)
now compares a fixed piecewise trend against the exposed quadratic voltage
proxies. Its [findings](docs/results/2026/11-18/monotone-charge-v1-findings.md)
retain 448 record-arm rows: the new RC arm improves B0027/B0028 macro RMSE by
10.93%/19.19%, while the simpler monotone Rint beats it in all three non-fitting
cells. All models still fail maximum-voltage diagnostics. This exposed-data
family comparison identifies no physical OCV/SOC or pack model, and preserves
the original negative voltage result.

The [prefix initial-state diagnostic](successors/initial-polarization-v1/README.md)
now conditions the frozen RC proxy on 30/100/300 s voltage prefixes and scores
one common late suffix. Its [findings](docs/results/2026/11-18/initial-polarization-v1-findings.md)
retain worsening in 10 of 12 cell/cutoff comparisons. Even a future-label
scalar optimum leaves about 94–119 mV macro RMSE. These 336 exposed-record
diagnostics identify no physical polarization and preserve the earlier failure;
the generic-bias control and information boundary remain explicit.

The [continuous RC energy audit](successors/continuous-rc-energy-v1/README.md)
now separates terminal work, resistor losses and branch storage under both
frozen voltage proxies. Across 112 exposed discharges, continuous integration
changes energy by at most 23.781 microWh while retaining the same nodal voltages.
Its [findings](docs/results/2026/11-18/continuous-rc-energy-v1-findings.md) preserve
the failed voltage target and distinguish circuit storage from identified
chemical energy or measured heat. No refitting or new validation sample occurs.

The [locally withheld voltage comparison](successors/nasa-voltage-model-v1/README.md)
now fits B0025, selects on exposed B0026 and opens B0027/B0028 only after a
coefficient/independent-audit seal. Its
[first findings](docs/results/2026/11-18/nasa-voltage-model-v1-findings.md)
retain a negative result: the selected one-RC proxy increases macro voltage RMSE
by about 1.1% in both evaluation cells. Both models fail the authored absolute
voltage diagnostics. The 149,675 fit/evaluation checks distinguish numerical
agreement from this failed model target. All four source histories are now
decoded across these separate stages; future reuse is exposed benchmark work.
No pack, thermal, life or physical-parameter validation is established.

The [NASA discharge intake](successors/nasa-discharge-intake-v1.0.1/README.md)
now adds two selected source-labeled V/I/T histories, 56 discharges and 32,676
recorded points. Its [findings](docs/results/2026/11-18/nasa-discharge-v1.0.1-findings.md)
show that first-crossing 2.7 V accounting reproduces all source Capacity values
within an outward 0.142801% diagnostic bound; using full records or declared
experiment stop voltages gives larger differences. The 198,543-check audit
retains every discharge and the sampling gaps. This is digital-record consistency,
with no pack, thermal or lifetime validation. The original voltage-only duplicate
finding remains unchanged. Redistribution rights and sensor uncertainty remain
unresolved; the acquired archive contains four files but only B0025/B0026 are
decoded. The original oversized-package exclusion is preserved separately.

The [inverse-processing successor](successors/reduction-inversion-v1/README.md)
now quantifies the water-pressure and fugacity changes required to reconcile
the two exposed oxygen means with six inherited PR composition boxes. Its
[findings](docs/results/2026/11-18/reduction-inversion-v1-findings.md) show that
all three 513.85 K cases would require negative water pressure if the frozen
fugacity scalar stayed fixed. All three 561.15 K cases pass that necessary
nonnegative-pressure test. The 226 exact audit checks concern a serialized
numerical benchmark; they do not reconstruct original processing or establish
physical accuracy, uncertainty or the cause of disagreement.

The [published-oxygen observation successor](successors/oxygen-observation-v1/README.md)
adds 26 source means with complete pure-water table coverage; two enter the
existing Henry kernel. Its [findings](docs/results/2026/11-17/oxygen-observation-v1-findings.md)
pass 1,411 checks and retain large nominal PR differences at reported total
pressure. Source reduction,temperature scale and IAPWS fit-family overlap
prevent an independent validation claim. Raw replicates remain unavailable.

The [finite binary oxygen/water successor](successors/oxygen-vle-v1/README.md)
now resolves six dual-solver coexistence candidates and decomposes apparent-
Henry processing effects. Its [findings](docs/results/2026/11-18/oxygen-vle-v1-findings.md)
pass 556 checks while retaining nominal source-mean differences of -57.26% and
-45.74% on the zero card. PR/IAPWS substitutes do not reproduce the original
experimental reduction;finite phase probes do not provide a global certificate.

The [global binary bound successor](successors/binary-global-v1/README.md)
now attempts interval bounds over every binary composition and physical volume.
Its [first outcome](docs/results/2026/11-18/binary-global-v1-findings.md) is
indeterminate in all six cases at the registered 8,191-cell budget per case.
The 44 unresolved cells cover 52–55% of each compact transformed domain.
Those v1 outcomes leave global stability and candidate optimality unresolved.

The [boundary-aware v2](successors/binary-global-v2/README.md) now closes all six
epsilon supporting planes over every binary composition and physical volume,
at the unchanged 0.000001 Gibbs/RT tolerance and original resource caps.
Its [findings](docs/results/2026/11-18/binary-global-v2-findings.md) pass 9,200
audit checks across 3,036 final cells. Candidate global Gibbs gaps are bounded
by 0.004273/0.004666 J per mole of mixture at the two retained conditions.
That v2 energy bound alone leaves composition isolation open; the earlier v1
indeterminate outcomes are preserved.

The [composition-localization successor](successors/binary-composition-v1/README.md)
now encloses the unique equilibrium phase pair of all six fixed binary models
in boxes of radius at most 0.1% of their retained candidate fractions. Its
[findings](docs/results/2026/11-18/binary-composition-v1-findings.md) pass 19,213
audit checks, distinguishing 2,973 inherited exclusions from 150 freshly
recomputed terminal exterior bounds. Existence and uniqueness apply at the
constructed bulk and guaranteed inner coexistence interval. With all other
processing factors frozen, the inverse-composition proxy changes by less than
0.101%. Exact point values, physical Henry accuracy and original experimental
processing remain unverified; no source observation or parameter is added.

EN-02: an offline battery pack accounting, simulation and constrained sizing
SDK. Python 3.11+; domain execution uses only the standard library.

Development delivery is integrated in [PR #1](https://github.com/alvarovillalbaa/storage-density/pull/1).
[Release status](docs/release-status.json) records verification and remaining
scientific evidence requirements.

```sh
PYTHONPATH=src python3.12 -m storage_density demo
PYTHONPATH=src python3.12 -m storage_density --help
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
```

Read the [source specification](docs/provenance/EN-02-storage-density.md),
[model and boundary](docs/references/model.md),
[acceptance map](docs/references/acceptance.md) and [thesis](reports/thesis.md).
The source permits a pack-accounting sensitivity release when available data
cannot support comparative chemistry claims. All included pack parameters and
duty cycles are invented. No empirical, lifetime, chemistry-superiority or
safe-operation claim follows from these results.

The [coupled-entropy successor](successors/coupled-entropy-v1/README.md)
couples a global quartic entropy remainder to the Neumann spectral gap in the
unchanged dimensionless regular-solution functional. Its
[findings](docs/results/2026/11-21/coupled-entropy-findings.md) tighten all 56
open sufficient upper thresholds by about 0.205–31.465% and add six uniform
global-minimum certificates. All 147 views, 1,470 old labels, old lower bounds
and 91 identified cases remain. All 56 critical intervals still have positive
width; material calibration, exact boundaries and physical battery improvement
remain unestablished.

An additive [reaction-screening v1](docs/references/chemistry-screening-v1.md)
module now computes theoretical charge and conditional specific energy from
balanced half-reactions, complete reactant mass and explicit voltage assumptions.
It includes externally supplied reactants and shows inactive-mass dilution.
Its analytic example is separate from the retained pack study and supplies no
measured chemistry ranking.

The additive [standard-state thermodynamics producer](docs/references/standard-thermodynamics-v1.md)
derives reversible and thermoneutral H2/O2 water-formation references from
coherent NIST-JANAF enthalpy/entropy at 298.15 K. It retains both complete-reactant
and explicitly different onboard-only mass boundaries. Its immutable JSON
payloads establish reference accounting, with no delivered device or pack claim.

The separate [gas thermodynamics producer](successors/gas-thermodynamics-v1/README.md)
now evaluates cited Shomate fits over 500–1000 K with explicit ideal-gas pressure
activities. All 18 first reference outputs and their fit-boundary diagnostic
passed [verification](docs/results/2026/11-17/gas-thermodynamics-v1-verification.json).
An [independent propulsion consumer](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/results/2026/11-17/gas-pressure-findings-v1.md)
accounts for compression and expansion between matched endpoints. Its reversible
net work is pressure-invariant; authored conditioning losses reduce it. These
are chemical reference values, with no installed storage or device ranking.

A separate [water nonideality successor](successors/water-nonideality-v1/README.md)
now resolves the IAPWS-IF97 ideal and residual water contributions at nine matched
states. Its [independent verification and findings](docs/results/2026/11-17/water-nonideality-v1-findings.md)
retain all first outcomes and exact replay on Python 3.11 and 3.12. At 500 K and
1 MPa, the model gives 4.3925% lower specific volume than its own ideal part.
Its mass-specific IF97 reference remains separate from the earlier molar
chemical reference; that water stage supplies no reaction or device result.

A [common cubic-residual successor](successors/cubic-gas-thermodynamics-v1/README.md)
now adds one pure-fluid Peng–Robinson model to the NIST H2/O2/H2O molar reference.
All 18 reused reaction conditions and nine dimensionless IF97 comparisons pass
[1,044 independent arithmetic checks](docs/results/2026/11-17/cubic-gas-thermodynamics-v1-findings.md)
and exact report replay on Python 3.11 and 3.12. The largest gross reversible-work
shift from ideal is 172.47 J/mol H2 (0.0771%). These are model-form sensitivity
results; empirical accuracy and installed performance remain open.
The [independent AE-03 PR consumer](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/results/2026/11-17/cubic-pressure-conditioning-v1-findings.md)
now closes 36 matched conditioning rows with 2,052 independent checks. Complete
reversible work is pressure-invariant at each T; real-gas enthalpy changes enter
conditioning heat, while authored directional losses reduce net work.

The [reactive-mixture successor](successors/reactive-mixture-v1/README.md)
now adds common-pressure H2/O2/H2O mixture activities and conditional homogeneous
stationary equilibria. Its [findings](docs/results/2026/11-17/reactive-mixture-v1-findings.md)
retain99 fixed states,63 PR candidates and9 ideal controls,with3,749 independent
checks and exact3.12/3.11 replay. Trace reactants remain explicit;authored binary
interactions,global phase stability and physical mixture accuracy remain open.

A [phase-witness successor](successors/phase-witness-v1/README.md) now tests
composition-changing splits while retaining all physical density roots. Its
[findings](docs/results/2026/11-17/phase-witness-v1-findings.md) identify 21
feasible lower-G splits among 483 screens, with 28,584 independent checks and
840 exact conservation predicates. All witnesses occur at 500 K and the
explicitly new 3/5 MPa anchors. Minimum-G root selection at fixed composition
does not suffice for global phase stability; the other 462 screens remain
uncertified. No optimized phase equilibrium or empirical calibration follows.

A [two-phase stationary successor](successors/phase-equilibrium-v1.0.1/README.md)
now solves composition-varying fugacity/material balances and independently
minimizes Gibbs for all21 exposed witnesses. Its
[findings](docs/results/2026/11-17/phase-equilibrium-v1-findings.md) pass11,563
checks and336 exact raw-ledger predicates. It preserves v1's seven initial-seed
failures and corrects only initialization in v1.0.1. Positive local curvature
and2,058 finite common-plane composition views do not certify global stability;
reactive phase equilibrium and measured mixture accuracy remain open.

An [external Henry comparison](successors/henry-comparison-v1/README.md) now
quantifies PR disagreement with the published IAPWS H2/O2 correlation at matched
pure-water saturation conditions. Its
[findings](docs/results/2026/11-17/henry-comparison-v1-findings.md) retain 41 of 42
cases outside an authored 20% screen. At 500 K, zero-card Henry errors are −20.8%
for H2 and −58.1% for O2. All 1,448 arithmetic checks pass; no parameter is fitted
and no finite-composition phase or device validation follows.

A separate [measured-voltage intake](docs/references/measured-voltage-intake-v1.md)
now retains licensed author CSVs and an offline audit. It found an identical
complete trace across two source-labeled cells and blocks the proposed validation
partition. The measured intake does not calibrate or validate the pack model.

The public API is `simulate(design, duty_cycle, initial_state)`,
`size(requirements, candidate_catalog)` and `compare(protocol)`. JSON records
carry explicit units and immutable input hashes. The CLI also accepts CSV duty
cycles; see [SDK and CLI examples](docs/references/commands.md) or run `--help`.
No other research repository
is needed for the demonstration. FND-01 validation is a separate offline check
using its already available validator. Source export replay is not installation.

For complete contract verification, use the [frozen revision](docs/runbooks/frozen-replay.md). Reproduce the retained numerical study with the following command.

```sh
PYTHONPATH=src:. python3.12 scripts/study.py replay
```

The study retains eight pilot and 816 main attempts. The final accounting and
verification corrections preserve every numerical outcome; see the thesis for
deviations and proof limits. Exported envelopes are under `results/contracts/`.
The SDK supports hypothetical inputs only; measured chemistry calibration and
physical operating qualification require a separate evidence-backed release.

No redistribution license is assigned to original code in this personal release.

[References](REFERENCES.md) · [Sources](SOURCES.md) · [Evidence limits](GAPS.md)
