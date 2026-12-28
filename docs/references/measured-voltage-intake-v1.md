# Measured voltage intake v1

Added 2026-11-16. This exploratory successor introduces genuine measured
voltage/time evidence while leaving the hypothetical pack simulator and its
frozen studies unchanged. Its useful result is a **denied validation boundary**:
one complete voltage trace is identical across two source-labeled cells, so the
proposed whole-cell split does not establish independent validation.

## Source, rights and acquisition

VOICILA Iulian-Teodor, ENACHE Bogdan-Adrian, VILCIU Irina and SERITAN
George-Calin, *Battery charge-discharge voltage curves*, IEEE DataPort,
Version 1, 2026, DOI [10.21227/cm0f-jg66](https://doi.org/10.21227/cm0f-jg66).
Measurements were made at the National University of Science and Technology
POLITEHNICA Bucharest. We acquired data from the
[creator's repository at commit ec8f3f3bc0898bb440432cb11a434250d6bcbb0c](https://github.com/BulyK47/battery-datasets/tree/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c).
The author identity in the commit metadata is Voicila Iulian. The public DOI
fetch was unavailable in this environment; its title/version are taken from
the pinned author README, not from an inspected IEEE workbook or DataPort page.

The creator's [LICENSE](https://github.com/BulyK47/battery-datasets/blob/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/LICENSE)
explicitly permits sharing/adaptation under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [archived license](../../successors/measured-voltage-intake-v1/source/SOURCE-LICENSE.txt)
and [complete creator README](../../successors/measured-voltage-intake-v1/source/SOURCE-README.md)
retain attribution, test conditions and the required related-publication citation:
Voicila, T. I.; Enache, B. A.; Mateescu, M. V.; Seritan, G. C. (2025),
*A high-speed multi-chemistry and multi-battery state-of-health screening system
for retired lithium-ion batteries*, UPB Scientific Bulletin Series C, 87(3),
WOS:001562110500021. The related paper itself was not inspected.

The source data/README/license bytes are unchanged. README/license local
filenames were renamed to identify their origin. Parser outputs are new derived
audits; the creators do not endorse these conclusions. CC BY applies to the
retained source data and documents; this adds no redistribution license to the
original SDK code.

Battery Archive was considered first. Its
[primary FAQ](https://www.batteryarchive.org/faq.html) directs bulk dataset
requests to the maintainers. We did not probe gated legacy download paths or
send an email. The selected author CSV source is independently public and
explicitly licensed. Local HTTPS DNS failed and GitHub's file-content endpoint
rejected files above 1 MB; the documented GitHub blob API supplied the complete
files by their public blob SHAs. Final bytes match the pre-download Git blob
identities, and local SHA-256 bindings are retained in
[acquisition.json](../../successors/measured-voltage-intake-v1/acquisition.json).
Only 2,503,810 source bytes were acquired: two CSVs plus README/license. No large
archive, workbook, dependency or environment was downloaded.

## Evidence scope and partitions

The creator dataset contains ten LiFePO4 cells. This intake selects the first
two APR serials listed in the creator README, before fetching their measured
CSV values. Each complete CSV contains three independently timed discharge
voltage columns. Charge CSVs and the other eight source-labeled cells were not
acquired. The nominal author metadata describes Lithium Werks APR cells of
1.1 Ah and 3.3 V; those ratings are not independently measured by this intake.

| Source-labeled physical cell | Author column ID | Planned role | Retained traces |
|---|---|---|---:|
| APREH171000701957 | BATT_001 | Development | 3 discharge runs |
| APREH171000707901 | BATT_002 | Reserved validation | 3 discharge runs |

The [initial pre-download protocol](../../successors/measured-voltage-intake-v1/protocol-initial.json)
records the selection, exact source sizes/blob identities, whole-cell roles,
units and 1.5-second gap rule. It is reconstructed byte-for-byte from the
pre-download patch record. After acquisition, a 10,000-hour numeric ceiling
was added to prevent floating-point interval overflow; selection, partitions
and gap rule were unchanged. This deviation is explicit in the
[active protocol](../../successors/measured-voltage-intake-v1/protocol.json)
and acquisition record. Cross-cell exact-duplicate checking was added after
the first chronology audit exposed matching first-run statistics. All intake
results are exploratory; the reserved partition was visible and quality-audited,
not blinded. No model was fit or selected.

Time in hours and voltage in volts are the only recorded channels. The author
declares nominal 1-second sampling, 23 ± 2°C ambient temperature and 65 ± 20%
relative humidity, a Tenma electronic load, NI USB-6251 acquisition and a custom
thermal chamber. Ambient conditions are metadata, not per-row temperature.
The source describes constant-current discharge profiles and separate standard
discharge conditions, but these CSVs contain no measured current channel or
unambiguous per-run numeric current map. The intake infers no current, capacity,
energy, Rint, cell temperature, thermal response, cycle life or pack feasibility.

## Audits and retained negative result

The standard-library parser checks the exact six-column header, physical cell
column identity, explicit h/V units, numeric finiteness and support, complete
time/voltage pairs, strictly increasing time, duplicate timestamps, missing
internal rows and gaps above 1.5 seconds. Unequal run lengths retain independent
trailing blank pairs. The parser does not sort, interpolate, truncate anomalies
or combine runs. Whole-cell assignments and source path confinement are checked;
all sources are size-bounded and matched to both Git blob SHA-1 and SHA-256.

All six trajectories pass those chronology/format checks and retain 101,719
recorded time/voltage pairs. Those pairs are not independent specimens. The
complete first run in both CSVs is identical: **3,764 raw time/voltage token
pairs** compare equal using a separate direct CSV-reader comparison. Both run
hashes are:

`7137394b5945462ed99f625786c2d4bdddf3d5249465bb94b4eb39c129e39f2f`

The fingerprint canonicalizes each numeric pair as Python float hexadecimal
strings separated by a comma and newline. A matching hash identifies duplicate
observations, not a cause. We do not infer whether this came from intentional
reuse, export copying, source metadata or another origin. The two source-labeled
cells cannot be promoted into two established independent validation specimens
from these files. No duplicate is dropped or replaced by a newly selected cell.

The [initial chronology-only audit](../../successors/measured-voltage-intake-v1/results/initial-chronology-only-audit.json)
is preserved with its narrower acceptance boundary. The
[final intake audit](../../successors/measured-voltage-intake-v1/results/intake-audit.json)
retains both complete files and marks `status: evidence_limited`,
`reserved_validation_partition_contaminated: true`, and validation readiness
denied. The [independent comparison](../../successors/measured-voltage-intake-v1/results/cross-cell-duplicate-audit.json)
confirms equality without reusing parser fingerprint code.

## Reproduction and next scientific action

Run the commands in the [successor README](../../successors/measured-voltage-intake-v1/README.md).
The read-only audit deliberately exits 1 for this retained evidence-limited
source. Nine focused tests cover analytic parser cases, wrong units/cell IDs,
missing voltage, nonfinite values, duplicates/gaps, whole-cell leakage, source
tampering/path escape, and the retained measured duplicate finding. The
[verification receipt](../results/2026/11-16/measured-voltage-intake-v1-verification.json)
records the checks and preserved frozen-source boundary.

Before empirical fitting, resolve the cross-cell source identity/duplicate
finding, obtain rights-cleared synchronized current/voltage/temperature traces
with complete specimen histories and numeric test protocols, and preregister
independent voltage, energy, thermal and degradation tolerances. Use a new
study protocol with disjoint whole specimens; this inspected intake is not an
untouched confirmatory holdout. No measured chemistry superiority or hardware
qualification is established here.
