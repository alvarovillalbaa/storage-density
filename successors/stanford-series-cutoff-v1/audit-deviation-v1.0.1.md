# Audit deviation v1.0.1

The frozen v1.0.0 audit stopped at the first series row with
`ValueError: individual cell coverage`. It parsed the raw workbook labels
`k1` through `k6` as strings and compared them to the serialized numeric
IDs `1` through `6`. The v1.0.1 audit validates those labels and converts
them to numeric IDs. It also accounts for JSON representing object keys
as strings. Both methods rebuild charge and terminal work from raw
samples. The original audit, protocol freeze and first scientific
capture are retained byte for byte.

```sh
python3.12 -B audit-v1.0.1.py
```
