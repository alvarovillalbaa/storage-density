# Voltage needed for 1 W of pack-terminal margin

The [fixed-cap headroom study](../hakadi-charge-power-headroom-v1/README.md)
finds the available modeled margin at the original crossover
and 1 mV above it. This exploratory successor increases
the terminal-power requirement by 1 W and finds the first
admissible cap for 80, 81 and 82 strings on the same voltage
grid. The four-quarter current tolerance remains 100 µA.

The earlier upper bounds exclude caps with insufficient
power. Prior rational window supports seed the unchanged
voltage crossover solver. A one-tick bracket establishes
the first grid cap meeting the 1 W reserve in the archive.
