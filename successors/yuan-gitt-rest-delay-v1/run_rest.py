"""Seal and replay the archived three-hour GITT rest comparison."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
from zipfile import ZipFile

from rest import need, read_member, summarize

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
ARCHIVE = HERE / "source/varied_cell_types.zip"
METHOD = ("README.md", "protocol.json", "rest.py", "run_rest.py", "audit_rest.py", "tests/test_rest.py")


def digest(path, algorithm="sha256"):
    with path.open("rb") as f:
        return file_digest(f, algorithm).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def claim(path, record):
    with path.open("xb") as f:
        f.write(encode(record))


def bind():
    plan, intake, acquisition = (HERE / p for p in ("protocol.json", "acquisition.json", "acquisition-plan.json"))
    plan, receipt, source = read(plan), read(intake), read(acquisition)
    observed, publisher = digest(ARCHIVE), digest(ARCHIVE, "md5")
    need(digest(intake) == plan["acquisition_sha256"] and digest(acquisition) == receipt["plan_sha256"]
         and observed == plan["archive_sha256"] == receipt["archive_sha256"]
         and publisher == source["publisher_md5"] == receipt["archive_md5"]
         and ARCHIVE.stat().st_size == source["expected_bytes"] == receipt["archive_bytes"]
         and receipt["status"] == "PASS", "pinned publisher archive and acquisition")
    with ZipFile(ARCHIVE) as z:
        members = [i for i in z.infolist() if i.filename.startswith("additional_cells_3hrest/")
                   and i.filename.endswith(".csv")]
        labels = {i.filename.split("/")[1].split("_")[0]: i.filename for i in members}
        need(sorted(labels) == plan["cell_labels"] and len(labels) == len(members)
             and all(i.file_size <= 50000000 for i in members), "exact long-rest source roster")
        recorded_index = {i["path"]: (i["bytes"], i["crc32"]) for i in receipt["members"]}
        need(all(recorded_index[i.filename] == (i.file_size, f"{i.CRC:08x}") for i in members), "pinned archive index")
    freeze = {"study": plan["study"], "archive_sha256": observed, "acquisition_sha256": plan["acquisition_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, labels, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned rest method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original rest capture")
    p = OUT / "study.json"
    need(digest(p) == pin, "externally pinned rest outcome")
    return read(p)


def evaluate(plan, labels, pin):
    cells, summary = {}, {}
    with ZipFile(ARCHIVE) as z:
        for label in plan["cell_labels"]:
            with z.open(labels[label]) as member:
                cells[label] = read_member(member, plan) | {"member": labels[label]}
            summary[label] = summarize(cells[label]["rests"], plan)
    all_rests = [r for c in cells.values() for r in c["rests"]]
    summary.update({kind: summarize([r for r in all_rests if r["direction"] == kind], plan)
                    for kind in ("charge", "discharge")})
    summary["all"] = summarize(all_rests, plan)
    return {"study": plan["study"], "freeze_sha256": pin, "source_sha256": plan["archive_sha256"],
            "cells": cells, "summary": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, labels, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh rest-delay study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(plan, labels, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical rest replay")
    print(digest(path))


if __name__ == "__main__":
    main()
