"""Independently check logged samples, extrema and last band violations."""

import argparse
from decimal import Decimal as D
from itertools import groupby
from zipfile import ZipFile

from run_rest import ARCHIVE, admit, bind, encode, need, recorded


def clock_ms(raw):
    hour, minute, seconds = raw.split(b":")
    return int((D(int(hour) * 3600 + int(minute) * 60) + D(seconds.decode("ascii"))) * 1000)


def literal_metrics(rows, plan, saved):
    base, volts = rows[-1][0], rows[-1][1]
    need(saved["reference_source_row"] == base and D(saved["reference_V"]) == volts, "literal last rest voltage")
    deviations = [(v - volts) * D(1000) for _, v in rows]
    end = plan["reference_s"]
    for delay in plan["landmarks_s"]:
        tail = deviations[delay:]
        lower, upper = min(tail), max(tail)
        peak = max(-lower, upper)
        at = delay + next(i for i, d in enumerate(tail) if abs(d) == peak)
        old = saved["landmarks"][str(delay)]
        need(old["source_row"] == rows[delay][0] and D(old["signed_delta_mV"]) == deviations[delay]
             and D(old["worst_remaining_mV"]) == peak and old["worst_second"] == at
             and old["worst_source_row"] == rows[at][0], "literal delay row and remaining envelope")
    for band in plan["thresholds_mV"]:
        last_violation = max((t for t, d in enumerate(deviations) if not -band <= d <= band), default=-1)
        need(saved["settling_s"][str(band)] == last_violation + 1 <= end, "literal last band violation")
    rule = plan["early_flatness"]
    first, last = rule["from_s"], rule["to_s"]
    movement = abs((rows[last][1] - rows[first][1]) * 1000)
    misleading = movement <= rule["change_at_most_mV"] and abs(deviations[last]) > rule["later_deviation_above_mV"]
    need(D(saved["early_change_mV"]) == movement and saved["false_flatness"] == misleading, "literal early flatness")


def audit_file(binary, plan, result):
    header = next(binary)
    need(header.startswith(b"Record number,State,Jump,Cycle,Steps,Current(A),Voltage(V),") and
         header.rstrip().endswith(b"Relative Time(h:min:s.ms),Date(h:min:s.ms)"), "literal source header")
    record = 0

    def fields():
        nonlocal record
        for line in binary:
            r = line.rstrip(b"\r\n").split(b",")
            record += 1
            need(len(r) == 11 and int(r[0]) == record, "independent raw row identity")
            yield r

    pulse, verified, prep_rows = None, 0, {}
    rest_rows = 0
    end = plan["reference_s"]
    groups = groupby(fields(), key=lambda r: int(r[4]))
    for position, (step, group) in enumerate(groups, 1):
        need(step == position, "exact source step sequence")
        if step <= 2:
            state = b"CCCV DChg" if step == 1 else b"Rest"
            written = list(group)
            need(all(r[1] == state for r in written), "source preparation state")
            prep_rows[state.decode("ascii")] = len(written)
        elif step % 2:
            start = last = next(group)
            state = start[1]
            need(state in (b"CC Chg", b"CC DChg"), "source CC direction")
            for last in group:
                need(last[1] == state, "uniform pulse label")
            pulse = ("charge" if state == b"CC Chg" else "discharge", [int(start[0]), int(last[0])], clock_ms(last[9]))
        else:
            raw = []
            record_out = result["rests"][verified]
            for second, r in enumerate(group):
                exact = f"{second // 3600}:{second // 60 % 60:02d}:{second % 60:02d}.000".encode("ascii")
                need(r[1] == b"Rest" and r[9] == exact and D(r[5].decode("ascii")).is_zero(), "raw zero-current grid")
                need(int(r[3]) == record_out["cycle"], "literal rest cycle")
                raw.append((int(r[0]), D(r[6].decode("ascii"))))
            need(len(raw) == end + 1 and step == record_out["rest_step"] and step - 1 == record_out["pulse_step"]
                 and pulse == (record_out["direction"], record_out["pulse_rows"], record_out["pulse_duration_ms"]),
                 "literal identified pulse and rest")
            literal_metrics(raw, plan, record_out)
            rest_rows += len(raw)
            verified += 1
    need(record == result["rows"] and prep_rows == result["preparation_rows"]
         and verified == len(result["rests"]) == 2 * plan["expected_pulses_per_polarity_and_cell"],
         "literal source row and pulse totals")
    return record, rest_rows


def check_aggregate(rests, plan, report):
    need(report["rests"] == len(rests)
         and report["short_pulses"] == sum(r["pulse_duration_ms"] != plan["nominal_pulse_duration_s"] * 1000 for r in rests)
         and report["false_flatness_count"] == sum(r["false_flatness"] for r in rests), "literal aggregate counts")
    for d in map(str, plan["landmarks_s"]):
        cases = [r["landmarks"][d] for r in rests]
        for delta, mx, count in (("signed_delta_mV", "worst_absolute_sample_delta_mV", "sample_exceedances"),
                                 ("worst_remaining_mV", "worst_remaining_mV", "remaining_exceedances")):
            values = sorted(abs(D(r[delta])) for r in cases)
            need(D(report["delays"][d][mx]) == values[-1]
                 and report["delays"][d][count] == {str(b): sum(v > b for v in values) for b in plan["thresholds_mV"]},
                 "aggregate delay max and exceedances")
    for b in map(str, plan["thresholds_mV"]):
        need(max(r["settling_s"][b] for r in rests) == report["maximum_observed_settling_s"][b],
             "aggregate maximum observed settling times")


def audit(plan, labels, study, pin):
    need(study["study"] == plan["study"] and study["freeze_sha256"] == pin
         and study["source_sha256"] == plan["archive_sha256"] and set(study["cells"]) == set(labels),
         "same frozen source and cell roster")
    scanned, rest_samples = 0, 0
    rests = []
    with ZipFile(ARCHIVE) as z:
        for label in plan["cell_labels"]:
            cell = study["cells"][label]
            need(cell["member"] == labels[label], "identified source member")
            with z.open(labels[label]) as f:
                n, count = audit_file(f, plan, cell)
            scanned += n
            rest_samples += count
            check_aggregate(cell["rests"], plan, study["summary"][label])
            rests.extend(cell["rests"])
    for kind in ("charge", "discharge", "all"):
        check_aggregate([r for r in rests if kind in ("all", r["direction"])], plan, study["summary"][kind])
    return {"status": "PASS", "source_rows": scanned, "rest_voltage_samples": rest_samples,
            "scored_rests": len(rests), "literal_delay_envelopes": len(rests) * len(plan["landmarks_s"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, labels, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    print(encode(audit(plan, labels, study, args.freeze_sha256) | {"study_sha256": args.study_sha256}).decode(), end="")
