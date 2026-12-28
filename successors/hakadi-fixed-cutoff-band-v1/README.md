# Cutoff bands for a single persistence-independent setting

This producer answers the [TalTech cutoff request](../../../energy-orchestration/successors/solar-hakadi-fixed-cutoff-v1/request.json)
using the four archived Hakadi cell discharges at the accepted
reference currents. It keeps both independent cell cutoff offsets
of ±25 mV and the initial imbalance of up to 50 mAh.
[Cell measurement archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

With a fixed voltage, longer sustained contact can only extend
the discharge. The latest persistence gives the adverse power
floor, and the earliest gives the adverse usable work. Across
voltage, the former increases and the latter decreases. The
solver brackets the two threshold boundaries using microvolt
probes and a strict exclusion at each failing probe. The argument
holds between probes, including jumps and exact first contact.

The audit clips the native time segments independently, integrates
work and validates the voltage strip witnesses. The paired output
uses nanowatts and nanowatt-hours per reconstructed series pair.
The EN-03 consumer applies the declared counts and AC conversion,
then checks fixed settings and additional offsets inside these bands.
Charging, physical protection and connected pack response require
separate measurements.
