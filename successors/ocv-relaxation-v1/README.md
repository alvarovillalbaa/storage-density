# LFP finite-rest voltage descriptors

The [protocol](protocol.json),[inputs](inputs.json) and [definitions](reference.md)
describe all18published LFP relaxation traces from four fixed CSV blobs.
The [acquisition](acquisition.json) retains7exact Git-verified bodies,including
metadata and license. All source bodies were exposed before the analysis freeze.

Anchor differences,finite-record settling and matched nominal-SOC charge/discharge
gaps use the last24hpoint as a finite reference only. They do not identify
equilibrium,physical uncertainty,an electrode OCV/stoichiometry map or a material
regular-solution fit. All earlier EN02 models and failures remain unchanged.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Phases are offline and standard-library only. Original source bodies remain
unchanged with [CC BY4.0 attribution](reference.md). No native SDK admission,
source workbook claim,pack-energy inference,hardware or operating authority
follows. First outputs are exclusive;scientific corrections require successors.
