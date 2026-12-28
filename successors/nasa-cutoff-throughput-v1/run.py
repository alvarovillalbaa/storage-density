"""Capture or reproduce the exact two-parameter cutoff comparison."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import json

from geometry import Timing, active_intervals, optimize, overlap, partitions
from inputs import HERE, constraints, direct_status, records, setup


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def scalar_row(gain, timely):
    return {"mixture": Q(0), "inverse_magnitude": 1 / Q(gain) if Q(gain) else Q(0), "timely": timely}


def parameters(arm, scale):
    w, inverse = arm["mixture"], arm["inverse_magnitude"]
    if not inverse:
        return {"drop_gain": Q(0), "throughput_V_per_Ah": Q(0)}
    return {"drop_gain": (1 - w) / inverse, "throughput_V_per_Ah": scale * w / inverse}


def right_endpoint_max(windows):
    """An overlap of closed-right intervals attains its count at a right endpoint."""
    return max((sum(a < x <= b or (a == x <= b and not opened) for a, b, opened in windows)
                for x in {b for _, b, _ in windows}), default=0)


def audit_certificate(timing, censors, certificate, ceiling, a=Q(0), b=Q(1)):
    branch = certificate[0]
    if branch == "relaxed":
        bound = right_endpoint_max(active_intervals(timing, censors, a, b))
        assert bound == certificate[1] <= ceiling
        return 1
    if branch == "arrangement":
        cuts = partitions(timing, censors, a, b)
        points = [*cuts, *((a + b) / 2 for a, b in zip(cuts, cuts[1:]))]
        bound = max(right_endpoint_max(active_intervals(timing, censors, x)) for x in points)
        assert bound == certificate[1] <= ceiling and len(cuts) == certificate[2]
        return 1
    mid = (a + b) / 2
    return (audit_certificate(timing, censors, branch, ceiling, a, mid) +
            audit_certificate(timing, censors, certificate[1], ceiling, mid, b))


def calculate(plan, pin):
    cohort_names = "nominal_1_A", "nominal_2_A"
    bundle = setup(plan)
    prior = bundle[-1]["summary"]["models"][plan["model"]]
    sources, roster = {x: {} for x in cohort_names}, {x: Counter() for x in cohort_names}
    for row in records(plan, bundle):
        label = row["cohort"]
        key = row["cell"], row["operation"]
        state = row["status"]
        roster[label][state] += 1
        sources[label][key] = (state, constraints(row) if state in ("crossed", "right_censored") else None)
    assert list(map(len, sources.values())) == [288, 100]
    assert roster == bundle[-1]["summary"]["observed"]
    arms, optima, certificates = {}, {}, {}
    for label, members in sources.items():
        timing = [data for state, data in members.values() if state == "crossed"]
        censors = [data for state, data in members.values() if state == "right_censored"]
        base = prior[label]["no_false_stops"]
        assert overlap(active_intervals(timing, censors, Q(0)))[0] == base["timely"]
        best = optimize(timing, censors, plan)
        assert best["timely"] >= base["timely"]
        certificates[label] = audit_certificate(timing, censors, best["certificate"], best["timely"])
        optima[label] = best
        scalar = scalar_row(base["gain"], base["timely"])
        chosen = scalar if scalar["timely"] == best["timely"] else {
            key: best[key] for key in ("mixture", "inverse_magnitude", "timely")}
        arms[label] = {"scalar_ceiling": scalar, "two_term_ceiling": chosen}
    arms["nominal_2_A"]["one_amp_two_term_transfer"] = {
        key: value for key, value in arms["nominal_1_A"]["two_term_ceiling"].items() if key != "timely"}
    transferred = prior["transferred"]
    arms["nominal_2_A"]["one_amp_scalar_transfer"] = scalar_row(transferred["gain"], transferred["timely"])

    reported = {label: {name: Counter() for name in cohort} for label, cohort in arms.items()}
    details = []
    checks = Counter()
    for row in records(plan, bundle, independent=True):
        label, cell, op = (row[k] for k in ("cohort", "cell", "operation"))
        status, data = sources[label][cell, op]
        assert status == row["status"]
        verdicts = {}
        for name, arm in arms[label].items():
            w, inverse = arm["mixture"], arm["inverse_magnitude"]
            verdict = direct_status(row, arm)
            if isinstance(data, Timing):
                windows = active_intervals([data], (), w)
                declared = any(a < inverse <= b or (a == inverse <= b and not opened)
                               for a, b, opened in windows) if inverse else False
                assert declared == (verdict == "timely"), (label, cell, op, name)
            elif status == "right_censored":
                assert (bool(inverse) and data.at(w) >= inverse) == (verdict == "false_stop")
            verdicts[name] = verdict
            reported[label][name][verdict] += 1
            checks["raw_first_crossing_arm_roles"] += 1
        details.append({"cohort": label, "cell": cell, "operation": op,
                        "status": status, "outcomes": verdicts})
        checks["source_records"] += 1
    assert checks["source_records"] == 388
    for label, cohort in arms.items():
        for name, arm in cohort.items():
            outcomes = reported[label][name]
            assert sum(outcomes.values()) == len(sources[label])
            assert "timely" not in arm or outcomes["timely"] == arm["timely"]
            if name.endswith("ceiling"):
                assert outcomes["false_stop"] == 0
            arm.update(parameters(arm, plan["throughput_scale_V_per_Ah"]), outcomes=dict(outcomes))
    checks["terminal_weight_cells"] = certificates
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "roster": roster, "arms": arms, "optima": optima, "records": details, "audit": dict(checks)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "replay"))
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    pin = args.freeze_sha256
    assert digest(HERE / "freeze.json") == pin
    manifest = load(HERE / "freeze.json")
    plan = load(HERE / "protocol.json")
    assert manifest["before_first_calculation"] and manifest["version"] == plan["version"]
    for path, expected in manifest["files_sha256"].items():
        assert digest(HERE / path) == expected
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()
        with (out / "first-attempt.json").open("xb") as marker:
            marker.write(encoded({"exclusive": True, "freeze_sha256": pin}))
    result = calculate(plan, pin)
    payload = encoded(result)
    path = out / "study.json"
    if args.action == "capture":
        with path.open("xb") as stream:
            stream.write(payload)
    else:
        assert path.read_bytes() == payload
    print(json.dumps({"status": "PASS", "study_sha256": digest(path), "freeze_sha256": pin,
                      "arms": result["arms"], "audit": result["audit"]}, default=str))


if __name__ == "__main__":
    main()
