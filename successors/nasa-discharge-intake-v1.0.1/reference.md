# Recorded discharge channels and conditional integration

The official NASA PCoE catalog links the retained public S3 archive and supplies
the Saha/Goebel attribution. Package metadata describes square-wave discharge,
0.05 Hz, 4 A amplitude and 50% duty, with different cell cutoff voltages. The
selected files contain source-local date vectors and V/I/T records; a source
label is not an independently authenticated serial number or complete prior life.

The package README names discharge load channels `Current_charge` and
`Voltage_charge`; the files actually use `Current_load` and `Voltage_load`.
Schema-only probes recorded that difference before seal. The code requires
those actual field names and keeps measured terminal channels separate from
load channels. The authored sign mapping is `i_measured=-Current_measured` and
`i_load=Current_load`, both expressed discharge-positive for comparison. No
absolute-value clipping, sign inference from a desired capacity or row deletion
is performed. Negative contributions remain signed.

## Three endpoints and an unresolved source label

Every discharge record is retained. The three separate integrations run over
the complete recorded time, the first downward voltage crossing of 2.7 V, and
the first crossing of the cell's declared discharge cutoff (2.0/2.2 V). Each
cutoff uses the source terminal voltage and linear interpolation inside the
crossing sample interval. Starting at/below a threshold gives zero supported
elapsed time; an unreached threshold retains the whole record and an explicit
false crossing flag. Oscillating voltage is not replaced by a monotone envelope.

The README labels `Capacity` as discharge capacity to 2.7 V while declaring
different experiment stop voltages. The intake compares every integration with
the recorded scalar but does not assume that this resolves its reduction
algorithm. A 1% authored discrepancy screen is descriptive, not a physical
acceptance, confidence or measurement-uncertainty bound. It is fixed before
evaluation and cannot select a preferred interpretation after seeing results.

## Charge and energy under the declared interpolation

Decoded finite IEEE samples enter exact Fraction arithmetic. Let a sample
interval last dt seconds, with voltage/current linear in normalized time u:
`v=v0+dv*u`, `i=i0+di*u`. For retained fraction theta in [0,1],

```
Q_Ah = dt/3600 * [i0*theta + di*theta^2/2]
E_Wh = dt/3600 * [v0*i0*theta
          + (v0*di+i0*dv)*theta^2/2 + dv*di*theta^3/3]
```

This integrates the product of the two interpolated channels. The trapezoid
of endpoint powers is reported separately; it generally differs when both
channels vary. Neither quadrature establishes the real waveform between
samples. The pulsed experiment makes that distinction material. Discharge
temperature is recorded, without fitting a heat balance or treating it as
cell-internal hotspot truth. Gaps above the authored two-second diagnostic are
retained warnings, not silently filled measurements or automatic exclusions.

The independent numerical control decodes primitive numeric bytes with native
`array.array` and explicit endian conversion, versus primary `struct.unpack`.
It integrates with Decimal90 trapezoid current and Simpson product quadrature,
compared with Fraction polynomial antiderivatives at a fixed absolute tolerance.
The MAT tree/field traversal is shared; this is not an independent full reader.
Source types, dimensions, complex flags, sizes and malformed/truncated inputs
have separate artificial controls. No MATLAB code, object or arbitrary payload
is executed. Compression and node/size limits are explicit.

## Provenance, coverage and reuse

The reader follows the manufacturer-authored
[MAT5 format description](https://moody-challenge.physionet.org/2020/matfile_format.pdf),
covering endian-aware tags, compressed matrices, nested structures and typed
numeric arrays. Direct MathWorks PDF access redirected to sign-in; this public
PhysioNet reference copy was read instead. Format/schema inspection before seal
did not compute measured quality, charge or energy results. This is exploratory
source intake, not a blind evaluation.

All charge/discharge/impedance operation dates and types are retained in source
order. Only discharge channel values are analyzed. Date vectors are not assigned
an invented timezone. Whole-trace hashes compare both voltage/time and all six
channels within and between selected cells. Equality establishes a duplicate
record, not its physical cause; cycles are not independent specimens.

The earlier voltage-only intake and its cross-cell duplicate remain unchanged.
These newly acquired source histories do not by themselves validate the pack
SDK, a chemistry ranking, cell thermal predictions, degradation or a life model.
No model is fit, no specimen is swapped after a quality result, and no calibrated
prediction interval or physical operating claim is made. Rights beyond local
research use remain unspecified. Independent reader verification, traceable
sensor uncertainty, source processing and genuine specimen-level model evaluation
remain future evidence requirements.
