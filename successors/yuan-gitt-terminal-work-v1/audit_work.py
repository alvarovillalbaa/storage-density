"""Verify work from literal source rows and compare pulse quadrature."""

import argparse
from collections import Counter
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from io import TextIOWrapper
from itertools import groupby

from run_work import DIRECTIONS, HEADER, admit, bind, encode, evaluate, need, recorded


def pulse(rows, targets, direction):
    pending = iter(sorted(targets))
    point = next(pending, None)
    exact, integral = {}, Decimal(0)
    before = None
    with localcontext() as ctx:
        ctx.prec = 65
        for row in rows:
            index = int(row[0])
            q, e, v, i = (Decimal(row[j]) for j in (7, 8, 6, 5))
            need(all(x.is_finite() and len(x.as_tuple().digits) <= 23 and -30 <= x.adjusted() <= 1
                     for x in (q, e, v, i)) and v > 0 and (i > 0 if direction == "charge" else i < 0),
                 "finite pulse readings and literal current polarity")
            if before is None:
                need(q == e == 0, "zero-origin step-local clocks")
            else:
                last_i, last_q, last_e, last_v = before
                need(q >= last_q and e >= last_e and (q > last_q or e == last_e), "nondecreasing pulse charge and work")
                integral += (q - last_q) * (v + last_v) / 2
                while point is not None and Q(q) >= point:
                    if Q(q) == point:
                        value, bracket = Q(e), [index, index]
                    else:
                        u, w = Q(last_q), Q(q)
                        value = ((w - point) * Q(last_e) + (point - u) * Q(e)) / (w - u)
                        bracket = [last_i, index]
                    exact[point] = (value, bracket)
                    point = next(pending, None)
            before = index, q, e, v
    need(point is None and before is not None and before[1] > 0 and before[2] > 0, "covered source pulse boundaries")
    return before[0], Q(before[1]), Q(before[2]), Q(integral), exact


def rebuild(archive, precedent, queries, counts, discrepancies):
    increments = {"charge": [], "discharge": []}
    q_sum, e_sum = (dict.fromkeys(increments, Q(0)) for _ in range(2))
    marks = {d: {Q(0): {"prefix_energy_Wh": Q(0), "source_rows": None}} for d in increments}
    expected = {row["capacity_row"]: (d, step, Q(row["pulse_charge_mAh"]) / 1000)
                for d, rows in precedent["curves"].items() for step, row in enumerate(rows)}
    scanned = 0
    order = []
    with TextIOWrapper(archive.open(precedent["member"]), encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        need(next(reader) == list(HEADER), "literal published work and capacity columns")
        for (state, step), source in groupby(reader, key=lambda r: (r[1], r[4])):
            rows = list(source)
            need(all(len(r) == len(HEADER) and int(r[0]) == scanned + j for j, r in enumerate(rows, 1)),
                 "literal source row continuity")
            scanned += len(rows)
            if state not in DIRECTIONS:
                need(state == "Rest" or state == "CCCV DChg" and step == "1", "preparation and rest remain excluded")
                continue
            direction = DIRECTIONS[state]
            expected_dir, ordinal, width = expected[scanned]
            need(expected_dir == direction and ordinal == len(increments[direction]), "same parent pulse ends and polarity")
            local = {q - q_sum[direction] for q in queries[direction] if q_sum[direction] < q <= q_sum[direction] + width}
            end, charge, work, integrated, bounds = pulse(rows, local, direction)
            need(end == scanned and charge == width, "literal source pulse endpoint")
            for q, (value, support) in bounds.items():
                marks[direction][q_sum[direction] + q] = {"prefix_energy_Wh": e_sum[direction] + value, "source_rows": support}
                counts["partial_or_exact_cut_rows"] += 1
            q_sum[direction] += charge
            e_sum[direction] += work
            increments[direction].append({"end_row": end, "capacity_Ah": charge, "energy_Wh": work})
            order.append(direction)
            counts["pulses_checked"] += 1
            counts["pulse_samples_integrated"] += len(rows)
            discrepancies.append((abs(work - integrated), precedent["member"], end, work, integrated))
    need(scanned == precedent["rows"] and order == ["charge"] * 20 + ["discharge"] * 20, "complete polarity sequence")
    counts["archival_records_checked"] += scanned
    return {"rows": scanned, "pulses": increments, "work": e_sum, "cuts": marks}


def audit(plan, earlier, saved, pin):
    counts = Counter()
    differences = []

    def reconstruct(*args):
        return rebuild(*args, counts, differences)

    expected = evaluate(plan, earlier, pin, reconstruct)
    need(encode(saved) == encode(expected), "independent exact terminal-work result")
    need(counts["pulses_checked"] == 400, "complete ten-branch-pair accounting")
    delta, member, end, energy, integral = max(differences)
    return {"status": "PASS", **counts, "maximum_trapezoid_error": {
        "absolute_mWh": 1000 * delta, "member": member, "pulse_end_row": end,
        "logged_mWh": 1000 * energy, "trapezoid_mWh": 1000 * integral,
    }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, earlier, freeze = bind()
    saved = recorded(admit(freeze, args.freeze_sha256), args.study_sha256)
    checked = audit(plan, earlier, saved, args.freeze_sha256)
    print(encode(checked | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
