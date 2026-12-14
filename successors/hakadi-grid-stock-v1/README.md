# Best deliverable work on a discrete cutoff grid

This study extends the [fixed-cutoff bands](../hakadi-fixed-cutoff-band-v1/README.md)
to report the maximum robust work for each registered combination of
parallel string count, voltage grid and extra common cutoff error.
It retains the original measured discharge records, maximum opening
imbalance and independent cell cutoff errors.
[Hakadi measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

The recorded adjacent microvolt probes bracket the power threshold.
For integer-microvolt offsets and grid settings, rounding the passing
endpoint plus the common error halfwidth up to the grid gives the
first admissible nominal cutoff. The setting is tested on power at
the lowest offset and the longest timer. At higher nominal settings,
the robust usable work can only fall. We enclose that work at the
chosen cutoff with the highest offset and shortest timer.

The exported power and work are per reconstructed series string at
the cell terminals. EN-03 joins those enclosures to the unchanged
TalTech charge and discharge specifications and dispatch evidence.
The curves are evidence about the stated models and tested specimens.
