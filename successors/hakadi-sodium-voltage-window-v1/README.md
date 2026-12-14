# Usable work in the voltage window of two Hakadi sodium-ion cells

Reuse all four paired static-test logs at the published 1C and 2C labels
for cells 1 and 2, each with test index 1. The source reports room
temperature and a listed cell mass of 37.5 g. Current, voltage and time
come from the reported regulated discharge samples. The CSV derivative
uses exact integer units of 1 ms, 100 µV and 100 µA, with discharge current
positive. Each original file's Git blob hash was checked against its
bytes and the commit's file identity.
[Source experiment and CC0 data](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130) ·
[File pins](source.json)

Use first contact with a voltage threshold. Integrate measured current
and the product of voltage and current under piecewise-linear time
reconstruction. The work ratio at a higher cutoff uses the same
trace's observed work to 2 V. The 1.5 V diagnostic retains any stop
censored by the selected phase. For each cell and cutoff, split the
difference of its two works at the smaller of the two extracted
charges. The signed remainder reflects where one trajectory continues
past the other. The shared charge is an electrical coordinate.

The combined sensitivity encloses first-contact work at effective
cutoffs 25 mV on either side of nominal, including the adjacent samples.
This is a deterministic scenario for threshold choice and sample timing.
Use listed mass only to express cell-level Wh/kg. This experiment
contains two specimens, different test histories and no controlled cold
condition.

Run `python3.12 -B study.py seal`, then `capture --freeze-sha256 PIN`
once. Use `replay --freeze-sha256 PIN --study-sha256 HASH` and
`audit.py --freeze-sha256 PIN --study-sha256 HASH` to verify the result.
The command `python3.12 -B source.py DIRECTORY` independently checks
the four upstream Git blobs and reproduces the decompressed extract.
