# Sparse sampling of GITT rests with early diagnostic coverage

The [one-second study](../yuan-gitt-sparse-reading-v1/README.md) found
six impossible discharge prefixes at ±1 mV. Every prefix became
compatible when two readings could be arbitrary. Here we retain
the original 200 rests and compare two predetermined clocks for
the one- and two-hour prefixes. The regular clock takes samples at
integer multiples of its stride, including zero and the cutoff.
The second clock adds every reading from seconds zero through 60.
No schedule depends on the voltages in any rest.
[Yuan and Stein archived measurements](https://zenodo.org/records/17201475)

Each forecast uses either zero or up to two arbitrary readings. Its
sharp outer interval comes from the same monotone concave shape,
now constrained at the selected physical sample times. The hull
of retained running lower bounds either reveals an impossible chord
or attains the lowest end voltage with a flat continuation. An
earlier lower bound and later upper bound limit the terminal slope.
Those bounds, the two attaining curves and every conflict are
recorded at the original seconds.

A deletion branch is needed only if it can remove a reading that
supports the current conflict or relevant bound. A held-out match
requires one feasible mask whose endpoint interval intersects the
terminal observation allowance. The forecast extrema are computed
before evaluating the held-out reading. The audit checks the
recorded polygonal curves and literal inequalities, and exhausts
all small irregular-clock masks independently.

Subsampling can hide a shape violation. We report that loss using
the dense zero-discard exclusions, separately from any loss of
two-discard midpoint precision. The comparison finds the least
read count among the registered clocks at each prefix duration.
It concerns finite-time voltage bounds under the tested shape and
voltage allowances on reused data. Specimen transfer and actual
instrument uncertainty remain open.
