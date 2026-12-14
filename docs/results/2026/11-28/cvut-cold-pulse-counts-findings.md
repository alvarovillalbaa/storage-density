# When the sodium-ion pack gains a pulse in the published cold test

At −5 °C, Finsterle et al. report **31** valid pulses with the Hakadi pack
charged to 16.0 V, **24** with the 15 Ah lead-acid benchmark and **14**
with the sodium pack charged to 14.4 V. Their test schedule has a 30 s
initial rest, 3 s pulses, and 5 min between pulses. The 25th pulse,
which supplies the first advantage over lead-acid at −5 °C, is
scheduled to finish **2 h 1 min 45 s** after the test begins. Through
the two-hour deadline, both the 16.0 V sodium and lead cases have
24 complete pulses available under that schedule.
[Publication, Fig. 3 and test plan](https://doi.org/10.1007/s00706-026-03469-y)

At −15 °C the source reports 11 valid lead-acid pulses and first-pulse
failure for both sodium cases. The analysis retains zero to one completed
sodium pulse to accommodate how that failure was described. At one
hour, the schedule has 12 available slots. Lead-acid covers a demand
of up to 11 completed pulses at **both** temperatures in these records.
The sodium results rule out a demand of two completed pulses at −15 °C.

| Deadline from test start | Slots available within the observed counts | −5 °C sodium, 16.0 V | −5 °C lead | −15 °C sodium, 16.0 V | −15 °C lead |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 h | 12 | 12 | 12 | 0–1 | 11 |
| 2 h | 24 | 24 | 24 | 0–1 | 11 |
| 2 h 1 min 45 s | 25 | 25 | 24 | 0–1 | 11 |
| 2 h 32 min 3 s | 31 | 31 | 24 | 0–1 | 11 |

## Mean completed pulses if the temperature is uncertain

For a specified probability $p$ of −15 °C and $1-p$ of −5 °C,
the sodium-minus-lead mean difference at the 25th slot is
between $1-12p$ and $1-11p$ pulses. Sodium is strictly ahead
for $p<1/12$ (8.33%), while lead is strictly ahead for $p>1/11$
(9.09%). These thresholds rise as the deadline permits more of
the mild-condition series. After all measured counts have saturated,
the two boundaries are $7/18$ (38.89%) and $7/17$ (41.18%).
At the boundary values ties remain possible. Between each pair
of bounds the first-pulse uncertainty matters. The stored frontier
covers every elapsed-time interval, with all 32 completion regimes
and both sodium charging regimes.

## Evidence boundary

Counts come from the article text. The six original workbook names
and published MD5 values are recorded for acquisition. The article
and workbook description were available. Binary workbook access and
the pulse-by-pulse audit are pending. The
derived deadlines use the intended rests and pulse durations. Measured
energy, voltage minima between samples, and other duty cycles need
the records and their own tests. The tested pack uses 1.3 Ah Hakadi cells.
The [ambient voltage-window study](hakadi-sodium-voltage-window-findings.md)
uses separate 1.5 Ah specimens. The −15 °C NFM 1C cell-cycling release
is a separate dataset still awaiting acquisition.
[Pack workbooks](https://zenodo.org/records/17459188) ·
[Cell cycling release](https://data.mendeley.com/datasets/4mztcdc4gt/1)

[Protocol and replay](../../../../successors/cvut-cold-pulse-counts-v1/README.md) ·
[Exact deadline frontier](../../../../successors/cvut-cold-pulse-counts-v1/results/study.json) ·
[Verification receipt](cvut-cold-pulse-counts-verification.json)
