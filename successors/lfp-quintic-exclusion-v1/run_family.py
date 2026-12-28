"""Freeze and reproduce the continuous quintic excess-entropy comparison."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-entropy-quintic-margin-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-entropy-quintic-margin-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_margin
from binodal import logarithm
from study import claim, digest, encode, need, read

from family import Family
from interval import Bound as B
from screen import run_cover


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["margin_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified quintic margin predecessor")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in paths.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,
             "confined exact input")
    old, ref, t0, _, prev = run_margin.bind()
    need(read(run_margin.FREEZE) == prev
         and digest(run_margin.FREEZE) == receipt["freeze_sha256"]
         and digest(run_margin.RESULT) == receipt["study_sha256"], "same frozen predecessor")
    _, old_ref, old_t0, fits, _ = run_margin.run_degree_six.run_retuning.ancestor.bind()
    need((old_ref, old_t0) == (ref, t0) and set(fits) == {"quartic", "quintic"}, "both frozen 260 C reference fits")
    names = ("README.md", "protocol.json", "run_family.py", "family.py", "interval.py",
             "screen.py", "audit_family.py")
    method = {"study": plan["study"], "source_sha256": paths,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return old | plan | {"reference_temperature_C": ref}, t0, fits, read(run_margin.RESULT), method


def comparison_domain(plan, name):
    domain = tuple(tuple(map(Q, plan["source"]["apex_composition"][s])) for s in ("left", "right"))
    probe = plan["figure6_holdout"]
    left, right = probe["li_poor_contacts"]
    floor = plan["cases"][name]["upper_contact_floor"]
    need(0 < Q(left[0]) < Q(left[1]) < Q(floor) <= Q(right[0]) < Q(right[1]) < 1,
         "upper contact relaxation with disjoint ordered bands")
    options = plan | {"figure6_holdout": probe | {"li_poor_contacts": [left, [floor, right[1]]]}}
    return domain, options


def build(plan, t0, fits, witnesses, marker, *, independent_log=None, reversed_probes=False):
    probe = plan["figure6_holdout"]
    delta = (Q(probe["temperature_C"]) - Q(plan["reference_temperature_C"])) / t0
    log = logarithm(probe["log_series_terms"], probe["log_decimal_places"]) if independent_log is None else independent_log

    def bounded_log(x):
        return B(*log(x).bounds())

    result = {}
    for name, options in plan["cases"].items():
        domain, settings = comparison_domain(plan, name)
        family = Family(fits[options["reference"]]["coefficients"], delta, bounded_log)
        record = run_cover(family, domain, settings, reversed_probes=reversed_probes)
        result[name] = {"reference": options["reference"],
                        "contact_bands": settings["figure6_holdout"]["li_poor_contacts"],
                        "certificate": record}
        print(f"{name}: {record['status']}, {record['visits']} apex cells", file=sys.stderr, flush=True)
    checkpoint = witnesses["cases"]["original_closures"]
    arm = checkpoint["certificate"]["arms"]["quintic"]
    contact = arm["300_C_isotherm"]
    need(checkpoint["graphical_margins"]["closures_inside_original_temperature_bands"] == [True, True]
         and checkpoint["graphical_margins"]["closures_inside_original_x_bands"]
         and contact["contacts_inside_figure6"] == [True, False]
         and arm["warming_minimum"]["status"] == "positive", "pinned lower witness with original closures")
    return marker | {"cases": result, "accepted_quintic_reference_witness": contact["coexistence_contacts"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh quintic family study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned quintic family method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, build(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned quintic family outcome")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == RESULT.read_bytes(), "byte-identical quintic family replay")
        print(digest(RESULT))
    else:
        from audit_family import audit
        result = audit(*inputs, read(RESULT), marker) | {"study_sha256": digest(RESULT)}
        sys.stdout.buffer.write(encode(result))


if __name__ == "__main__":
    main()
