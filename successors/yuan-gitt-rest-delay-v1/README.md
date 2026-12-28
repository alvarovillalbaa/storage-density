# Recorded relaxation during three-hour GITT rests

This study acquires the Yuan and Stein archive identified in the
[Warwick comparison](../../docs/results/2026/11-27/m50-rest-alignment-findings.md).
The five long-rest CSVs cover five named commercial cell types. Each
contains 20 charging and 20 discharging GITT pulses followed by
three-hour rests. Cell labels come from the source filenames. The publisher
describes the varied-cell tests as C/20, with a nominal one-hour pulse
and ambient 25 ±1 °C. [Publisher record and CC BY 4.0 terms](https://zenodo.org/records/17201475)

For every consecutive CC pulse and zero-current rest, retain the
observed pulse duration, even when it is shorter than the nominal
hour. The initialization discharge and rest are counted separately.
Require a complete, contiguous, one-second relative-time grid from
the start of each admitted rest through 10,800 s.

At 60, 180, 600, 1,800, 3,600 and 7,200 s compare the actual logged
voltage with the last sample of the same rest. Record the signed
difference, the largest absolute deviation among all later observed
samples including the landmark, and the row supporting that deviation.
For the 1, 5 and 10 mV bands, record the earliest sample from which
all later observed samples stay in band. The early-flatness diagnostic
counts rests whose 60–180 s change is at most 1 mV but whose 180 s
sample remains more than 10 mV from the three-hour reference. Charge
and discharge remain identifiable on every record. These comparisons
use observed samples and their recorded relative clock.

The three-hour voltage is a finite-time reference. The analysis gives
no between-sample or longer-time guarantee. Repeated pulses within a
file share a specimen and test history. The archive's separate
30-minute runs are retained as source members for a later comparison
with its own specimen and state-of-charge checks.

The acquisition stage checked the publisher's length and MD5 and
recorded a SHA-256. Before sealing the scientific method, format
reconnaissance read the headers, step counts, time grids, sign
metadata and first preparation current fields. The outcome uses the
first sealed comparison of the selected rest voltages. [Acquisition](acquisition.json)
