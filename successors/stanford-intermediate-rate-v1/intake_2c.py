"""Reproduce the 2C trace extract from hash-pinned published workbooks."""

import argparse
import csv
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name("stanford-discharge-energy-v1")
FIELDS = ("workbook", "step_s", "voltage_v", "current_a", "surface_c")
HEADER = ("Step_Time(s)", "Step_Index", "Voltage(V)", "Current(A)", "Surface_Temp(degC)")
NAMESPACE = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def archive_reader():
    spec = spec_from_file_location("stanford_step5_reader", SOURCE / "study.py")
    source = module_from_spec(spec)
    spec.loader.exec_module(source)
    return source.worksheet


def selected_rows(path, worksheet):
    rows = worksheet(path)
    header = next(rows)
    if tuple(header[c] for c in "CDEFG") != HEADER:
        raise ValueError(f"unexpected columns in {path.name}")
    count = 0
    ended = False
    for row in rows:
        if float(row["D"]) != 5:
            ended = count > 0
            continue
        if ended:
            raise ValueError(f"discontinuous step 5 in {path.name}")
        count += 1
        yield path.name, *(row[c] for c in "CEFG")
    if not count:
        raise ValueError(f"missing step 5 in {path.name}")


def independent_rows(path):
    with ZipFile(path) as book, book.open("xl/worksheets/sheet1.xml") as body:
        for _, element in ET.iterparse(body, events=("end",)):
            if element.tag != NAMESPACE + "row":
                continue
            entries = {}
            for cell in element.findall(NAMESPACE + "c"):
                address = cell.attrib["r"]
                if address[0] in "CDEFG" and address[1:].isdigit():
                    entries[address[0]] = cell.get("t"), cell.findtext(NAMESPACE + "v")
            step = entries.get("D")
            if step is not None and step[0] != "s" and step[1] is not None and float(step[1]) == 5:
                yield path.name, *(entries[col][1] for col in "CEFG")
            element.clear()


def compressed_csv(out, rows):
    with out.open("xb") as f, gzip.GzipFile(fileobj=f, filename="", mode="wb", mtime=0) as gz, \
            io.TextIOWrapper(gz, encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


def extract(path, out, manifest):
    records = {p["filename"]: p for p in manifest["files"]}
    expected = records[path.name]
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if path.stat().st_size != expected["size"] or digest != expected["sha256"]:
        raise ValueError(f"published workbook differs for {path.name}")
    rows = list(selected_rows(path, archive_reader()))
    if rows != list(independent_rows(path)):
        raise ValueError(f"two extractors disagree for {path.name}")
    compressed_csv(out, rows)
    return {"workbook": path.name, "source_bytes": len(raw), "source_sha256": digest,
            "step5_samples": len(rows), "extract_sha256": sha256(out.read_bytes()).hexdigest()}


def join(folder, out, manifest):
    def all_rows():
        for entry in sorted(manifest["files"], key=lambda v: v["filename"]):
            name = entry["filename"]
            if not re.fullmatch(r"(LFP|NCA|NMC)_k[1-6]_2C_(05|25)degC\.xlsx", name):
                raise ValueError(f"unexpected release member {name}")
            with gzip.open(folder / (name + ".csv.gz"), "rt", encoding="ascii", newline="") as stream:
                rows = csv.reader(stream)
                if tuple(next(rows)) != FIELDS:
                    raise ValueError(f"wrong extracted columns for {name}")
                for record in rows:
                    if record[0] != name:
                        raise ValueError(f"wrong extracted identity for {name}")
                    yield record
    compressed_csv(out, all_rows())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("extract", "join"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--manifest", type=Path, default=HERE / "source-manifest.json")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    if args.action == "extract":
        print(json.dumps(extract(args.source, args.output, manifest), sort_keys=True))
    else:
        join(args.source, args.output, manifest)
        print(sha256(args.output.read_bytes()).hexdigest())
