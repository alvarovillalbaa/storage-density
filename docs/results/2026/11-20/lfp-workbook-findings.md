# LFP workbook recovered: representation agrees, metrology stays open

Last updated: 2026-11-20

The [successor](../../../../successors/lfp-workbook-v1/README.md) acquires the
exact 466,798-byte source workbook already listed in the inherited Git tree.
Its Git blob and SHA-256 match the frozen acquisition plan. The generic text
fetch rejected binary content; the failure and explicit-base64 transport
successor are retained. The verified source body remains once; its temporary
transport file was removed. No old source body was downloaded again or changed.

The complete [Header transcription](../../../../successors/lfp-workbook-v1/header-transcription.json)
now retains 303 nonempty cells and 23 merged ranges. Header B40/B42/B44 confirms
the source descriptions of nominal 60-second sampling, 23 °C ± 2 °C ambient
setpoint and 10 GOhm input impedance. Rows 18/19 identify the two LFP labels
and nominal battery properties. Row 32 supplies DAQ specifications, but not
the selected range or per-experiment calibration. The literal accuracy text,
including ambiguous number formatting, stays unchanged. Generic ADC/chamber
specifications are not per-point uncertainty or a validated 1 mV budget.

All four selected LFP sheets were compared with the exact existing CSV bodies:

| Comparison | Result |
| --- | ---: |
| Numeric cells | 31,702 |
| Voltage / timestamp cells | 25,938 / 5,764 |
| Exactly equal rational values | 10,139 |
| Different exact decimal values | 21,563 |
| Equal under the declared 15-significant-digit rounding map | 31,702 |
| Unmatched cells under that map | 0 |
| Old canonical time/voltage trace hashes reproduced | 18 / 18 |

Largest representational differences are exactly **2E-16 V** and **3.5E-14 h**
(**1.26E-10 s**). These are source-format differences, not measurement error or
physical clock calibration. The fixed rounding map is a successful numerical
reconciliation; it does not authenticate the author's export algorithm.
Every comparison, both source lexemes and its exact difference remain in the
[31,702-cell tape](../../../../successors/lfp-workbook-v1/results/cell-comparisons.json.gz).
The logical tape is 1,820,286 bytes; its canonical identity is separate from
the 135,876-byte gzip container.

No older mathematical result is recomputed against replacement workbook
values. Existing CSV clocks, voltages, eighteen canonical digests, earlier
fits/certificates and negative outcomes retain their original interpretation.
The twelve other chemistry sheets are listed but not numerically analyzed.
Eighteen correlated traces do not become eighteen independently authenticated
physical cells.

The [related article](https://www.mdpi.com/2313-0105/11/5/186), selected sections
3–5, describes one-second logging, an FIR moving-average filter and a different
APR charge-current description. The workbook/README describes minute sampling
and raw data. These descriptions remain separate: neither a related-paper
link nor format agreement authenticates row-level correspondence, processing
history or the paper's accuracy claims. Independent DOI-host retrieval failed
and is not claimed. See the [source review](../../../../successors/lfp-workbook-v1/source-review.json).

Twenty authored controls per runtime, separate ElementTree versus DOM readers,
rational versus Decimal rounding, four exact phase replays, fourteen complete-
report corruption refusals, six derived FND artifacts with eighteen tamper
refusals and all 383 CSV rows / 1,359 cells pass. Native checks retain 25 unit
tests per runtime, 824 attempts, independent accounting of 816 main rows and
31 old FND records. Root checks and preservation are in the
[owner receipt](lfp-workbook-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-20/lfp-workbook-verification.json).

Next evidence is the selected acquisition range, calibration records, physical
serial/lot and filtering/clock/current/temperature history. No physical RC,
equilibrium, SOC, chemistry ranking, pack model or native parameter admission
follows. No new primary measurement, hardware, operation, publication or
recovered-laptop merge occurred. Installation and fresh source export remain
storage-gated; the acquisition/stdlib evidence remains below its declared cap.
