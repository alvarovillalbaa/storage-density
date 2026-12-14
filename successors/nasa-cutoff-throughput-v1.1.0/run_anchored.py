"""Reopen the frozen throughput design with an upper-boundary sweep."""

import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent / "nasa-cutoff-throughput-v1"

sys.path.insert(0, str(DESIGN))
from anchored import solve, verify


def original_runner():
    spec = importlib.util.spec_from_file_location("registered_throughput_design", DESIGN / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("capture", "replay"))
    cli.add_argument("--freeze-sha256", required=True)
    args = cli.parse_args()
    basis = original_runner()
    digest, load, encoded = basis.digest, basis.load, basis.encoded
    pin = args.freeze_sha256
    assert digest(HERE / "freeze.json") == pin
    manifest = load(HERE / "freeze.json")
    plan = load(HERE / "protocol.json")
    assert manifest["before_first_anchored_calculation"] and manifest["version"] == plan["version"]
    assert digest(DESIGN / "freeze.json") == plan["design_freeze_sha256"]
    design = load(DESIGN / "freeze.json")
    assert design["before_first_calculation"]
    for base, files in ((HERE, manifest), (DESIGN, design)):
        for path, sha in files["files_sha256"].items():
            assert digest(base / path) == sha
    study_plan = load(DESIGN / "protocol.json")
    study_plan["version"] = plan["version"]
    output = HERE / "results"
    if args.action == "capture":
        output.mkdir()
        with (output / "first-attempt.json").open("xb") as stream:
            stream.write(encoded({"freeze_sha256": pin, "exclusive": True}))

    def traced(timing, censors, settings):
        print(f"Tracing {len(timing)} late boundaries", flush=True)
        result = solve(timing, censors, settings)
        print(f"Certified {result['timely']} timely stops", flush=True)
        return result

    basis.optimize = traced
    basis.audit_certificate = verify
    result = basis.calculate(study_plan, pin)
    result["design_freeze_sha256"] = plan["design_freeze_sha256"]
    audit = result["audit"]
    audit["traced_and_scored_late_boundaries"] = audit.pop("terminal_weight_cells")
    blob = encoded(result)
    path = output / "study.json"
    if args.action == "capture":
        with path.open("xb") as stream:
            stream.write(blob)
    else:
        assert path.read_bytes() == blob
    print(encoded({"status": "PASS", "study_sha256": digest(path), "freeze_sha256": pin,
                   "arms": result["arms"], "audit": audit}).decode(), end="")


if __name__ == "__main__":
    main()
