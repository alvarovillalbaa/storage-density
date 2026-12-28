# Stanford discharge service with a surface-rise budget

The [parent study](../stanford-power-floor-v1/README.md) limits service
by voltage and specific power. This successor adds the measured surface
temperature of the same 72 step-5 discharges, preserving all 18
specimens, two currents and two chamber conditions. It asks whether
a requested uninterrupted duration survives a 2 K or 5 K rise budget
at the registered 300 W/kg floor. The grid retains the zero-power and
325 W/kg controls. The listed masses and the 3.0 V threshold are
unchanged. [Data article](https://doi.org/10.1016/j.dib.2021.106894) ·
[Frozen deposit](https://doi.org/10.17632/kxsbr4x3j2.2)

Each result ends at the first contact with any active limit. Voltage,
current and surface temperature are linearly reconstructed from their
decimal strings. Power is their electrical product divided by listed
mass. For positive channels every interval reaches its power minimum
at an endpoint. Equal-sign slopes make the product monotone and
opposite-sign slopes make it concave. Identify the first failing
endpoint, then enclose the first power root by rational bisection.
Voltage and surface-rise roots are rational. Integrate the quadratic
terminal power exactly to both bounds on the first contact. A trace
already touching a limit at the opening has zero uninterrupted service.

Voltage has a constant offset in ±25 mV. Surface temperature admits
independent ±0.25 K errors on each registered reading, including the
first reading. For the rise from the first reading, the pointwise
highest path uses the lowest baseline and highest subsequent readings.
The pointwise lowest path reverses both choices. The extremal rise
offset is zero at the opening and reaches ±0.5 K at the second
sample, with linear interpolation in between. These two error vectors
are attainable over the whole trace. The thermal budgets and error
magnitudes are authored sensitivity values.

The joint adverse arm uses the lower voltage and the higher rise
path. The favorable arm reverses both. Service duration and delivered
terminal work are monotone in these directions, so the severe bounds
over all registered errors are sharp apart from the numerical
enclosures. At a requested dwell, the cell can launch either of its
two original current runs. The worse and better corners are attainable
for both runs under the assumed independent trace-level errors. Each
model summary reports the number of its six specimens covering the dwell
and the longest common dwell across all six.

Thermal work loss on a **single original trace** is the integral of
terminal power from the earlier thermal stop to the electrical stop,
or zero if electrical service ends first. For a fixed thermal path
this nonnegative integral increases with voltage offset. A later
thermal stop reduces it. Thus the smallest loss combines lower voltage
with favorable temperature, and the largest combines higher voltage
with adverse temperature. These are mixed uncertainty corners. The
outputs retain those loss bounds for each original trace.

An independent Decimal implementation scans contacts with an analytic
power root and reintegrates the loaded work. It checks both stored
event coordinates and grouped dwell results, plus the electrical-only
outcomes against the previous study. The primary runtime uses only
the standard library.

    python3 -B -m unittest discover -s tests
    python3 -B run.py seal
    python3 -B run.py capture --freeze-sha256 FREEZE
    python3 -B run.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
    python3 -B audit.py --freeze-sha256 FREEZE --study-sha256 STUDY

Seal and capture apply to a fresh version. The attempt marker precedes
the calculation. Shared cell-model names, geometry, chemistry and
listed mass are confounded. This retrospective surface signal does
not give core temperature, internal heat-generation parameters or
limits for a load-controlled pack.
