# Prior-pulse memory and the GITT slope mismatch

At a 1 mV maximum residual, adding earlier pulse diffusion tails
provides a shared-slope fit for **14 of the 50** previously mismatched
pairs in the 10–60 s relaxation window. **Twenty-five of the 50**
remain excluded for every admissible clock and every finite
nonnegative set of prior pulse amplitudes. The remaining **11**
stay unresolved. These 50 pairs were previously known to fit on
their individual branches with separate slopes. [Model and proof](../../../../successors/gitt-history-v1/reference.md)

| Rest window | Prior slope mismatches at 1 mV | New shared fit with history | Still excluded | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| 10–30 s | 19 | 8 | 10 | 1 |
| 10–60 s | 50 | 14 | 25 | 11 |

The main test allows each earlier source pulse an independent
nonnegative amplitude from zero to twice the current pulse's
effective amplitude. The proof covers the first onset at any
finite time at or before the first observation. New finite fits use
the original sample-gap midpoints and a common positive earlier-pulse
ratio selected from the frozen trials. The two branch offsets are
independent. [Protocol](../../../../successors/gitt-history-v1/protocol.json)

Across all 63 isolated-pulse exclusions in the longer window at
1 mV, 16 have a new fit, 35 stay excluded and 12 stay unresolved.
The proof for 33 of the 35 exclusions also holds without the
twofold cap. Their supporting rest constraint forces a negative
common slope. Nonnegative history can only decrease the loaded
coordinate difference and increase the relaxation difference,
preserving the disjoint slope bounds. At 5 mV, all four longer-window
slope mismatches still satisfy this directional obstruction, all at
pulse 36 in traces labelled 8, 10, 16 and 32 minutes.

The ledger retains 176,320 source observations, 190 pulses, 380
paired windows and 1,800 assessed window and tolerance combinations.
The audit independently decodes 528,960 numeric fields, verifies
7,200 history-aware supporting pairs and rechecks 2,248 isolated
supports for exclusions without an amplitude cap. It checks 3,966
voltage points belonging to new finite fits. The complete study and
audit reproduce exactly in Python 3.11 and 3.12.
[Complete study](../../../../successors/gitt-history-v1/results/study.json) ·
[Independent audit](../../../../successors/gitt-history-v1/results/audit.json) ·
[Owner verification](gitt-history-verification.json)

The result concerns a linear semi-infinite diffusion response on the
recorded NMC811/graphite cell. Initial concentration profiles, physical
diffusivity, material geometry and the individual electrode and
interfacial contributions remain unresolved.
[Source measurements](https://data.mendeley.com/datasets/98thdkgp8z/1)
