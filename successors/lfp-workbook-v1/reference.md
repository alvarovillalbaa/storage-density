# Source attribution and numerical interpretation

Last updated: 2026-11-20

Source: VOICILA Iulian-Teodor, ENACHE Bogdan-Adrian, VILCIU Irina and SERITAN
George-Calin, *24-hour raw OCV relaxation dataset for rechargeable batteries
with different chemistries*, IEEE DataPort, DOI 10.21227/651q-8v82, version 1.
Header B12 and the inherited README/LICENSE declare CC BY 4.0. The exact
[public repository version](https://github.com/BulyK47/battery-datasets/tree/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/ocv-relaxation-24h)
supplies the workbook. Git-object identity binds that representation; no signed
history, physical provenance or separate DOI-host record is authenticated.

Header B40/B42/B44 describe nominal sampling, ambient setpoint and input
impedance; rows 18/19 describe the LFP labels; row 32 lists DAQ specifications.
The selected voltage range and calibration per experiment are absent. Keep
the literal accuracy text and its unresolved number formatting. A nominal
ADC resolution, generic accuracy or chamber specification is not an error
bound on every point. Merged N18:N25 and E61:E76/F61:F76 convey shared metadata,
not independent repeated observations. Blank merged cells are never filled
into the numeric source matrices.

The related [2025 article](https://www.mdpi.com/2313-0105/11/5/186)
was inspected in selected methods/results sections. Its described one-second
logging, FIR processing and APR charge current differ from the descriptions
of this workbook/README. These descriptions do not establish which processing
chain or physical specimens produced each admitted row. The paper's reference
OCV and accuracy claims are not independently reproduced here.

For each selected numeric cell, preserve both stored decimal lexemes and
compare their exact rational values. Separately round the XML value to fifteen
significant decimal digits, using nearest with ties to an even last digit.
For x!=0, write 10^e<=|x|<10^(e+1), scale by 10^(14-e), round the exact rational
to an integer and undo the scale. A separate Decimal precision-15 calculation
audits this map. Agreement supports only the declared representational
reconciliation. Disagreements remain; no physical tolerance or clock correction
is introduced. The original eighteen CSV-based canonical digests remain the
source identities for all older mathematical studies.
