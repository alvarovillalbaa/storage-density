"""Verify the CC0 source CSVs against the checked-in discharge extract."""

import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha1
from io import StringIO
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
HEADER = ("source", "time_ms", "voltage_100uV", "discharge_100uA")


def exact_ticks(value):
    ticks = Q(value) * 10000
    if ticks.denominator != 1:
        raise ValueError("off-grid upstream observation")
    return ticks.numerator


def verify_originals(directory):
    manifest = json.loads((HERE / "source.json").read_bytes())
    result = StringIO()
    out = csv.writer(result, lineterminator="\n")
    out.writerow(HEADER)
    for entry in manifest["rows"]:
        raw = (directory / entry["name"]).read_bytes()
        blob = f"blob {len(raw)}\0".encode("ascii") + raw
        if len(raw) != entry["bytes"] or sha1(blob).hexdigest() != entry["pin"]:
            raise ValueError("upstream bytes differ from the commit-pinned blob")
        rows = csv.reader(StringIO(raw.decode("ascii")), strict=True)
        if next(rows) != ["step", "mode", "time", "voltage", "current"]:
            raise ValueError("unexpected source columns")
        count = 0
        for step, mode, t, v, i in rows:
            if step == "2" and mode == "3":
                out.writerow((entry["name"], int(t), exact_ticks(v), -exact_ticks(i)))
                count += 1
        if count != entry["samples"]:
            raise ValueError("source stage sample count changed")
    with gzip.open(HERE / "discharges.csv.gz", "rb") as stored:
        if result.getvalue().encode("ascii") != stored.read():
            raise ValueError("source reconstruction differs from retained extract")
    print("Four Git blobs match every retained sample.")


if __name__ == "__main__":
    verify_originals(Path(sys.argv[1]))
