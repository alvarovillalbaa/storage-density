# Complete GITT recovery retains finite-delay dependence

The [versioned recovery](../../../../successors/gitt-recovery-v1/README.md)
now preserves all five complete electrical compressed members from Thenaisie,
Ahmad and Lee (2022), [DOI10.17632/98thdkgp8z.1](https://data.mendeley.com/datasets/98thdkgp8z/1).
The source reports a1Ah NMC811/graphite pouch cell,20°C,1Cdischarge pulses and
2.5%SOCresolution under varied rest times. Source attribution and declared
CC BY4.0 are retained; no new measurement or specimen experiment was performed.

All five public requests completed with exact HTTP206ranges, the previously
registered objectETag and expected byte lengths. Local ZIPheader/directory
bindings, DEFLATEterminal state/size andCRC32 agree. The **4,838,334compressed
bytes** decode to the complete **176,320time/current/voltage rows and528,960
numeric cells**. The original narrow data-only interpreter accepted every member.
No NumPy,SciPy,pickle loader,notebook/source function or arbitrary constructor
was executed. All original failed downloads and the earlier sandbox-escalation
refusal remain; the denied LFP403route and escalated probe were not retried.
The whole ZIP publisherSHA256 remains unverified. Member integrity does not
authenticate instrument provenance.

| Source rest label, min | Complete source rows | Rest runs | Supported offset slots |
| --- | ---: | ---: | ---: |
| 4 | 12,480 | 38 | 152 |
| 8 | 21,603 | 38 | 152 |
| 10 | 26,135 | 38 | 152 |
| 16 | 39,805 | 38 | 152 |
| 32 | 76,297 | 38 | 152 |

The unchanged registered sampling code retains all source samples, including
two intermediate-current-band samples per trace. There are no clock reversals
or equal consecutive timestamps in this recovered cohort. Each of the190rest
runs has all four0/1/10/60second source pairs; no target was interpolated,borrowed
past a rest run or omitted. Actual recorded offsets equal those four requested
offsets here. The last-active/first-rest bracket widths are1or2seconds. Zero
offset is the first recorded rest sample, not the physical switching instant.

The recorded diagnostic is

rho(delay) = (V_after - V_before) / (abs(I_before) - abs(I_after)).

Both this ratio and signed deltaV/deltaI remain in every result. Recorded source
currents are nonpositive in all five traces; that observed sign is preserved,
without treating it as authenticated instrument polarity. All760selected ratios
are positive. Their20source-label/offset summaries retain minima,medians,maxima,
sign counts,actual offsets and sample brackets.

| Source rest label, min | Median rho at0s, approximate Ω | Median rho at60s, approximate Ω |
| --- | ---: | ---: |
| 4 | 0.07615000 | 0.11440000 |
| 8 | 0.07705000 | 0.11405000 |
| 10 | 0.07610000 | 0.11235000 |
| 16 | 0.07631526 | 0.11242240 |
| 32 | 0.07673069 | 0.11226730 |

In all **190paired rest runs**, rho(60s) exceeds rho(0s). The difference has an
outward minimum enclosure[0.02881152,0.02881153]Ω, median enclosure
**[0.03752251,0.03752252]Ω** and maximum enclosure[0.35511145,0.35511146]Ω.
These display bounds enclose arithmetic on the carried binary64 ratios; they
are not instrument uncertainty or confidence intervals. No extreme or negative
source value was filtered. The difference between two medians in the table is
not substituted for the median paired difference.

This finite-delay dependence supplies no physical ohmicR0,charge-transfer,
diffusion,equilibrium,OCV,SOC,entropy or identified RCparameter. The
[unchanged authored counterexample](../../../../successors/gitt-step-v1/sampling-limit.md)
still demonstrates a timing ambiguity within its one-RC model. Five trace labels
do not establish five independent cells,randomized treatments or matched SOC/
history. No causal rest-duration effect or chemistry ranking is estimated.

The [complete study](../../../../successors/gitt-recovery-v1/results/study.json)
carries every760offset slot. The [window CSV](gitt-recovery-windows.csv) reconciles
760rows/12,160cells. The [lossless source table](../../../../successors/gitt-recovery-v1/results/source-rows.csv.gz)
contains176,320rows/881,600fields, including explicit source identities and
binary64 hex values. It is generated from the preserved source member bodies,
without executing source code. A separate bit-stream readback checks every
decoded value, including zero signs, against each original decoded trace hash.

The [auditor](../../../../successors/gitt-recovery-v1/results/audit.json) shares
the pinned binary decoder explicitly. It independently enumerates rest runs,
reselects indices under the same binary64target convention and reconstructs
760pair calculations with Decimal80. Its1e-12absolute-plus-relative guard is
numerical. No independent source decoder,second assessor or physical validation
is claimed. Twelve new controls and21parent controls per runtime, four exact
study/audit replays on Python3.11/3.12,14report refusals and two source-bit
refusals pass. Six FNDartifacts, one five-trace dataset record and18hash/producer/
unit refusals retain the full cohort and its boundaries. A trace-level dataset
record is distinct from176,320nested source points.

Native checks retain25units per runtime,824pilot/main attempts,816independent
Decimal main balances,31FNDrecords and the original632feasible/184infeasible
main outcomes. The maximum normalized native residual remains4.092728e-13.
All earlier mathematical studies,failed scientific/protocol versions and
preparation refusal remain unchanged. No native or consumer model is admitted.

The [owner receipt](gitt-recovery-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/gitt-recovery-verification.json)
record frozen metadata and portfolio preservation. The new acquisition plan
entered the asynchronous initial snapshot and is counted separately from files
predating this workstream; the [baseline note](../../../../../docs/results/2026/11-21/gitt-recovery-baseline-note.json)
records that timing without discarding any old-file protection.

Next:independent physical serial/metrology,source polarity and actuator/sample
clock review,then an explicitly identified model and truly separate cells/
conditions before parameter transfer. Separate thermal members and the full
four-rate LFPcandidate remain unacquired and unused. No thermal/lifetime or pack
calibration,hardware action,operating authority,publication or recovered-laptop
merge occurred. Storage Guard found9.5GiB free versus34GiB required; no install,
environment,build,worktree or source-tree copy was created. Fresh export/install
remain gated. The full research portfolio goal remains active.
