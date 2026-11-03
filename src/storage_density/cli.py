"""JSON and CSV entry points; errors fail closed with a nonzero exit status."""

import argparse
import csv
import json
from pathlib import Path
import sys

from . import compare, simulate, size
from .fixtures import design, scenario
from .model import design_parameters, encoded, validate_duty


def load(path):
    def reject(value):
        raise ValueError(f"Non-finite JSON constant {value}")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key {key}")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), parse_constant=reject, object_pairs_hook=unique)


def read_csv(path, metadata):
    duty = load(metadata)
    with Path(path).open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["start_s", "duration_s", "load_W", "charge_W", "ambient_C"]:
            raise ValueError("CSV headers: start_s,duration_s,load_W,charge_W,ambient_C")
        duty["rows"] = [{key: float(value) for key, value in row.items()} for row in reader]
    validate_duty(duty)
    return duty


def main(argv=None):
    parser = argparse.ArgumentParser(description="EN-02 hypothetical pack sensitivity SDK; DC bus, s/W/degC")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo")
    validate = sub.add_parser("validate")
    validate.add_argument("design")
    sim = sub.add_parser("simulate")
    sim.add_argument("design"); sim.add_argument("duty"); sim.add_argument("state")
    sim.add_argument("--csv", help="Replace duty JSON rows using CSV: start_s,duration_s,load_W,charge_W,ambient_C")
    sizing = sub.add_parser("size"); sizing.add_argument("requirements"); sizing.add_argument("catalog")
    comp = sub.add_parser("compare"); comp.add_argument("protocol")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            req = scenario("demo", "continuous")
            result = simulate(design(), req["duty_cycle"], req["initial_state"])
        elif args.command == "validate":
            result = design_parameters(load(args.design))
        elif args.command == "simulate":
            duty = read_csv(args.csv, args.duty) if args.csv else load(args.duty)
            result = simulate(load(args.design), duty, load(args.state))
        elif args.command == "size":
            result = size(load(args.requirements), load(args.catalog))
        else:
            result = compare(load(args.protocol))
        sys.stdout.write(encoded(result).decode())
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "error", "reason": str(exc)}), file=sys.stderr)
        return 2
