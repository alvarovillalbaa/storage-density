"""Verify opening failures and clock deadlines with independent Decimal chord scans."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
import gzip
import json
import sys

from run_v2 import FIRST, HERE, base, bind, digest, frozen, read, require

sys.path.insert(0, str(FIRST))
from audit_latency import Chords, TOLERANCE, match
sys.path.pop(0)


def verify(result, prior, stats):
    bias, floor = D(prior["readout_bias_halfwidth_V"]), D(prior["floor_V"])
    scale = D(prior["threshold_codes_per_V"])
    group_by_name = base.roster(prior)
    archive = defaultdict(list)
    with gzip.open(base.RAW, "rt", encoding="ascii", newline="") as infile:
        for row in csv.DictReader(infile):
            archive[row["workbook"]].append((D(row["step_s"]), D(row["voltage_v"]), -D(row["current_a"])))
    require(archive.keys() == result["raw_openings"].keys() == group_by_name.keys() and
            sum(map(len, archive.values())) == prior["cohort"]["raw_samples"], "complete workbook and sample roster")
    traces, touches = {}, {}
    below, censored = [], []
    for name, samples in archive.items():
        v = samples[0][1]
        card = result["raw_openings"][name]
        match(card["opening_voltage_V"], v, "first recorded voltage")
        if v < floor:
            below.append(name)
            require(card["state"] == "already_below_floor", "already below before any command can complete")
            continue
        track = Chords(samples)
        touch = track.latch(floor)
        if touch is None:
            censored.append(name)
            require(card["state"] == "right_censored", "unobserved first touch")
            continue
        traces[name] = track
        touches[name] = (touch, track.work(touch))
        require(card["state"] == "in_domain_touch", "observed eligible first touch")
        match(card["first_touch_s"], touch, "first floor touch")
        match(card["ideal_work_Wh"], touches[name][1], "integrated ideal work")
    require((sorted(below), sorted(censored), sorted(traces)) ==
            (result["opening_failures"], result["right_censored"], result["eligible"]), "exact opening partition")
    require(result["full_roster_in_domain"] == (not below and not censored), "scope matches opening evidence")
    require(result["bias_only_threshold_mV"] == (floor + bias) * scale and
            result["by_delay_s"].keys() == set(prior["delay_s"]), "registered guard and delays")
    stats["verified_opening_failures"] = len(below)
    stats["eligible_traces"] = len(traces)

    def carried_work(name, threshold, delay, card=None):
        track = traces[name]
        early, late = (track.latch(D(threshold) / scale + err) for err in (bias, -bias))
        due = touches[name][0]
        require(early is not None and late is not None and early <= late and late + delay <= due + TOLERANCE,
                "independent extreme-bias timing checks")
        energy = track.work(min(early + delay, due))
        if card is not None:
            match(card["earliest_complete_s"], early + delay, "earliest switch completion")
            match(card["latest_complete_s"], late + delay, "latest switch completion")
            match(card["earliest_work_Wh"], energy, "terminal work from raw chords")
        stats["bias_endpoint_checks"] += 2
        return energy

    for tag, row in result["by_delay_s"].items():
        cases = row["cases"]
        delay = D(tag)
        require(cases.keys() == traces.keys(), "the fixed in-domain roster")
        impossible = sorted(n for n, (touch, _) in touches.items() if touch + TOLERANCE < delay)
        require(impossible == row["too_late_even_at_opening"], "time-zero misses")
        stats["misses_even_at_opening"] += len(impossible)
        local = {}
        local_energy = {}
        for name, case in cases.items():
            due = touches[name][0]
            trace = traces[name]
            match(case["deadline_s"], due - delay, "registered deadline")
            code = case["minimum_threshold_mV"]
            if name in impossible:
                require(code is None, "cannot certify a pre-origin command")
                continue
            require(type(code) is int, "integer millivolt threshold")
            previous = trace.latch(D(code - 1) / scale - bias)
            require(previous is None or previous + delay > due + TOLERANCE, "one less millivolt misses")
            stats["predecessors_rejected"] += 1
            local[name] = code
            local_energy[name] = carried_work(name, code, delay, case["local_guard"])

        def check_common(card, names, all_members):
            members = [n for n in names if n in traces]
            code = card["threshold_mV"]
            require(card["eligible_count"] == len(members), "common roster size")
            if not members or not all(n in local for n in members):
                require(code is None, "common code unavailable")
                return
            expected = max(local[n] for n in members)
            require(code == expected and card["binding_traces"] == sorted(n for n in members if local[n] == expected),
                    "independently certified common threshold")
            total = extra = D(0)
            for n in members:
                archived = cases[n]["common_guard"] if all_members else None
                work = carried_work(n, code, delay, archived)
                total += touches[n][1] - work
                extra += local_energy[n] - work
            require((card["mean_foregone_uWh"], card["mean_incremental_uWh"]) ==
                    (round(total * 1_000_000 / len(members)), round(extra * 1_000_000 / len(members))), "paired work costs")
            stats["common_certificates"] += 1

        check_common(row["common_on_in_domain_subset"], traces, True)
        require(row["by_model_condition"].keys() == set(group_by_name.values()), "all model-condition strata")
        for group, card in row["by_model_condition"].items():
            names = [name for name, label in group_by_name.items() if label == group]
            require(card["original_count"] == len(names), "original stratum size")
            check_common(card, names, False)

    inverse = result["by_additional_guard_mV"]
    require(inverse.keys() == set(map(str, prior["fixed_additional_guard_mV"])), "registered inverse margin list")
    for margin, row in inverse.items():
        code = (floor + bias) * scale + D(margin)
        require(row["threshold_mV"] == code and row["by_trace_supported_delay_s"].keys() == traces.keys(), "inverse guard roster")
        allowed = {}
        for name, track in traces.items():
            allowed[name] = touches[name][0] - track.latch(code / scale - bias)
            match(row["by_trace_supported_delay_s"][name], allowed[name], "individual delay frontier")
            stats["inverse_per_trace_checks"] += 1
        least = min(allowed.values())
        match(row["supported_delay_s"], least, "common inverse delay")
        require(row["binding_traces"] == sorted(n for n, d in allowed.items() if abs(d - least) < TOLERANCE),
                "attaining inverse trace")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    args = cli.parse_args()
    plan = read(HERE / "protocol.json")
    pin = args.freeze_sha256
    frozen(plan, pin)
    prior = bind(plan)
    path = HERE / "results/study.json"
    result = read(path)
    require(read(path.with_name("first-attempt.json")) == {"exclusive": True, "freeze_sha256": pin}, "pinned first-attempt marker")
    require((result["study"], result["freeze_sha256"]) == (plan["version"], pin), "pinned successor study")
    stats = dict.fromkeys(("verified_opening_failures", "eligible_traces", "bias_endpoint_checks", "predecessors_rejected",
                           "common_certificates", "misses_even_at_opening", "inverse_per_trace_checks"), 0)
    with localcontext() as ctx:
        ctx.prec = 72
        verify(result, prior, stats)
    print(json.dumps({"status": "PASS", "study_sha256": digest(path), **stats}))


if __name__ == "__main__":
    main()
