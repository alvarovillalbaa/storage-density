# Source admission and provenance

Reviewed locally on 2026-11-20. One assessor; no independent scientific or legal
review. Original response bodies/headers are retained without normalization.

The selected candidate is Thenaisie, Ahmad and Lee (2022),
[Electro-thermal measurements of an NMC811/graphite cell](https://data.mendeley.com/datasets/98thdkgp8z/1),
DOI [10.17632/98thdkgp8z.1](https://doi.org/10.17632/98thdkgp8z.1).
The retained [public record](source/nmc-public-record-http1) reports one 1 Ah
NMC811/graphite pouch cell, 1C discharge pulses at 2.5% SOC resolution and 20°C,
with varied rest times. Electrical channels use a Neware BTS4000 5V6A; calorimeter
channels are separate. These are source descriptions, without authenticated
physical serial, instrument calibration, uncertainty or an independent campaign.
The publisher declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
This work adds acquisition/intake metadata and authored mathematical controls;
it does not modify or numerically analyze a complete measured trace.

The 16,213,529-byte raw archive has five electrical NPY members labeled 4, 8,
10, 16 and 32 minutes, five separate thermal members, an example notebook and a
Mac resource fork. The [retained index](source/nmc-index.json) binds the directory
and exact range plans to object ETag `ed05bb0dacd60ecc5088e4a1ee87dca1`.
All five electrical members are required. No thermal inference is made.
The publisher's whole-archive SHA256 was recorded from metadata but is **not
verified**: the whole archive was not acquired. ZIP CRC is a transport-integrity
check, not authentication of measurement provenance.

The complete notebook's raw DEFLATE bytes were acquired, decoded with bounded
length/end/CRC checks and parsed as JSON. Its 17 code/markdown source cells were
read as documentation. They describe arrays of dictionaries with `time` in
seconds, `current` in amperes and `voltage` in volts, loaded using
`allow_pickle=True`. No notebook source or outputs were executed; no arbitrary
unpickling is used. The raw numeric serialization is only partially exposed:
headers declare 12,480, 21,603, 26,135, 39,805 and 76,297 points, respectively.
These are header counts, **not points decoded or validated**. Current polarity
and exact switch timing remain unauthenticated.

The initial alternative was Pozzato, Li, Lee, Ko and Onori,
[Constant current experiments, electric vehicle real-driving profiles, and
GITT experiments for a LiFePO4/graphite battery cell](https://data.mendeley.com/datasets/68rs3d99zc/2),
DOI [10.17632/68rs3d99zc.2](https://doi.org/10.17632/68rs3d99zc.2).
Its retained README documents 49 Ah LFP/graphite at 25°C and four GITT rates.
Its license is CC BY NC 3.0, distinct from the NMC source. The complete four-file
cohort is 68,919,307 bytes; the first file alone is 68,378,136 bytes and already
contains compressed MATLAB data. A 256-byte format prefix, metadata, README and
cell-properties image were acquired. No complete GITT numeric original was
acquired. The download-all HEAD returned 403 and was not retried. The
[deferred-cohort record](lfp-cohort-deferred.json) prevents replacing the complete
four-rate question with the three small files. No LFP/NMC ranking is made.

Source-specific rights apply separately. The retained public website client was
read only to discover the documented public route, never executed or relicensed
as scientific data. No external source, notebook, image or web-client copyright
is assigned to this project's original code. These files remain private local
evidence. No publication, commercial redistribution, independent specimen
validation, thermal/pack calibration or operating authority is established.
