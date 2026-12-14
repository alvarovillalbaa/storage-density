# Latency and threshold margin for a modeled disconnect

The [bypass interval](../stanford-bypass-minimum-v1/README.md) assumes
instantaneous bypass. This analysis isolates the timing precursor to a
switch, using the same 72 single-cell traces. It keeps the 3.0 V model
floor and a static signed bias of at most 25 mV. It assumes continuous
comparison and a fixed delay between a latched command and disconnection.

Let T be the first true 3.0 V touch. A delay d requires the command by
T−d. For a reported-voltage threshold h, the hardest bias for timing is
+25 mV. The smallest required h is 25 mV above the minimum true voltage
attained up to and including T−d. Rounding the result upward to a
millivolt yields the least feasible code. Take the largest code across
all traces to certify a common threshold. If T−d precedes the first
sample, advancing the threshold cannot rescue the trace. The prefix
minimum accounts for voltage rebounds before the deadline.

The other bias endpoint gives the earliest possible stop. Integrating
interpolated voltage times current to that stop gives a lower bound on
standalone terminal work. Comparing a retrospectively chosen local
threshold and a common threshold exposes the price of using one code.
The inverse calculation fixes a guard increment and subtracts the
latest latch time from T to obtain the supported model delay.

The timing certificate applies to interpolated single-cell measurements
and a specified delay and bias. Switching transients, sampled threshold
detection, connected-pack bus operation and field protection remain
unverified.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_latency.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_latency.py --freeze-sha256 <recorded-pin>
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-switch-latency-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-switch-latency-verification.json)
