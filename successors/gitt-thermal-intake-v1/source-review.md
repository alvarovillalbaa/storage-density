# Published thermal source boundary

Primary source: [Mendeley Data V1](https://data.mendeley.com/datasets/98thdkgp8z/1),
Thenaisie, Ahmad and Lee (2022), DOI 10.17632/98thdkgp8z.1. The page describes
a 1 Ah NMC811/graphite pouch cell, 1C discharge pulses, 2.5% SOC increments,
20 degC ambient, a Neware BTS4000 5V6A cycler and a separate in-house
isoperibolic calorimeter. These are source declarations, not authenticated
cell identity, calibration, uncertainty or clock synchronization.

The retained notebook was read as JSON, with no cell or saved output executed.
Cells 6–7 describe `time` in seconds and `sensor_top` / `sensor_bottom` in
volts, converting the latter to millivolts for display. Cells 13–14 describe
electrical time, current and voltage in seconds, amperes and volts. The
example's optional Savitzky–Golay settings are not adopted. The notebook's
`np.load(..., allow_pickle=True)` is not executed; a bounded data-only profile
admits only the exact declared channel schema. No calibration coefficient,
clock registration, physical serial mapping or uncertainty is supplied by
these 17 cells.

The publisher abstract for [Power Sources Advances 16, 100097](https://doi.org/10.1016/j.powera.2022.100097)
describes exponential thermal-transient fitting for shorter-rest entropy
extraction. The full article returned HTTP403 and was not read or retried.
Its method does not license a local conversion of sensor volts to heat or
entropy without the missing calibration and synchronization evidence.

Ordinary curl and Node requests failed DNS before any body. Both refusals
remain in `acquisition.json` and `acquisition-node.json`. The existing native
Chrome transport loaded the public dataset page; the exact first file link
was saved directly into `raw/nmc-complete-browser.zip`. Its complete bytes
match the previously retained publisher digest. Native UI did not expose
HTTP headers or ETag; those are not claimed. `acquisition-browser.json`
records every directory entry, CRC and NPY header, with zero numeric rows
decoded. The source page declares CC BY4.0; local attribution is retained,
without claiming an independent rights review or permission to publish.

The complete object closes the old missing-thermal-body and whole-archive
hash boundaries only. Frozen electrical studies remain historical evidence
with their originally stated limitations. Literal equal timestamps or
overlapping ranges cannot establish a shared physical clock.
