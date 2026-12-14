"""Independent raw-chord audit of guarded work suprema and witnesses."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
import json
import sys

from run_work import HERE, PARENT, bind, check, digest, frozen, read, row_id, settings

sys.path.insert(0, str(PARENT))
from audit_headroom import raw_conditions
sys.path.pop(0)


def voltage_chords(curves, active, start, stop, loss):
    knots = {start, stop}
    for k in active:
        q = curves[k].q
        knots.update(q[bisect_right(q, start):bisect_left(q, stop)])
    points = [(q, sum(curves[k].value(q) for k in active) - loss) for q in sorted(knots)]
    return [(a, b, x, y) for (a, x), (b, y) in zip(points, points[1:])]


def path(curves, latest, removed, start, drop):
    end = sorted({q for k, q in latest.items() if k not in removed and q > start})
    out = []
    for a, b in zip([start, *end], end):
        active = [k for k, q in latest.items() if k not in removed and q > a]
        out.extend(voltage_chords(curves, active, a, b, (len(curves) - len(active)) * drop))
    return out


def at(a, b, x, y, q):
    return x + (y - x) * (q - a) / (b - a)


def reverse_work(chords, floor):
    """Report each positive chord's suffix work up to the first floor event."""
    later = Q(0)
    stop = chords[-1][1] if chords else None
    for a, b, x, y in reversed(chords):
        if x > floor or y > floor:
            lo = a if x >= floor else a + (b - a) * (floor - x) / (y - x)
            hi = b if y > floor else a + (b - a) * (x - floor) / (x - y)
            carry, through = (later, stop) if y > floor else (Q(0), hi)
            vl, vr = at(a, b, x, y, lo), at(a, b, x, y, hi)
            yield lo, hi, vl, vr, carry, through
            if x > floor:
                later = carry + (hi - lo) * (vl + vr) / 2
                stop = through
                continue
        later, stop = Q(0), a


def work_at(chord, charge):
    lo, hi, x, y, carry, _ = chord
    return carry + (hi - charge) * (at(lo, hi, x, y, charge) + y) / 2


def earliest(curve, deadline, low, high):
    knots = sorted({Q(0), deadline, *curve.refinement(deadline, low, high)})
    eligible = []
    for a, b in zip(knots, knots[1:]):
        if curve.available(a, low, high):
            eligible.append((a, a))
        if curve.available((a + b) / 2, low, high):
            eligible.append((a, b))
    return eligible, [b for _, b in eligible]


def first_on_chord(spans, ends, lo, hi, bus_open):
    for i in range(bisect_left(ends, lo), len(spans)):
        a, b = spans[i]
        if a >= hi:
            return None
        if a == b:
            if lo <= a and (a > lo or not bus_open):
                return a, True
            continue
        q = max(a, lo)
        if q < min(hi, b):
            return q, q > a and (q > lo or not bus_open)
    return None


def fixed_horizon(curves, deadline, floor, chords):
    if sum(c.v[0] for c in curves.values()) <= floor:
        return Q(0), False
    for a, b, x, y in chords:
        if y <= floor:
            return a + (b - a) * (x - floor) / (x - y), False
    return deadline, True


def audit_scenarios(curves, row, old, prior, plan, totals):
    low = Q(plan["cell_floor_V"])
    latest = {k: c.cutoff(low) for k, c in curves.items()}
    deadline = min(latest.values())
    forced = [k for k, cutoff in latest.items() if cutoff == deadline]
    full = voltage_chords(curves, curves, Q(0), deadline, Q(0)) if deadline else []
    widths = plan["bias_halfwidths_V"]
    allowed = {w: {k: earliest(curve, deadline, low, low + 2 * Q(w)) for k, curve in curves.items()}
               for w in widths}
    initial = {k: curves[k].cutoff(low + 2 * max(map(Q, widths))) for k in curves}
    for w in widths:
        records = old["by_error_V"][w]
        check(all(latest[k] == Q(records["latest_cutoff_Ah"][str(k)]) and
                  curves[k].cutoff(low + 2 * Q(w)) == Q(records["early_cutoff_Ah"][str(k)]) for k in curves),
              "independent raw cutoff charges")
    for d in plan["bypass_drops_V"]:
        drop = Q(d)
        deadline_chords = path(curves, latest, forced, deadline, drop)
        branches = {k: path(curves, latest, (k,), t, drop) for k, t in initial.items() if t < deadline}
        for f in plan["bus_floors_V"]:
            floor = Q(f)
            horizon, intact = fixed_horizon(curves, deadline, floor, full)
            dead_gain, dead_stop = Q(0), horizon
            if intact:
                for chord in reverse_work(deadline_chords, floor):
                    a, _, v, _, _, stop = chord
                    if a == deadline and v > floor:
                        dead_gain, dead_stop = work_at(chord, deadline), stop
            best = {w: (dead_gain, True) for w in widths}
            found = {w: set() for w in widths}
            saved = {w: row["by_bias_V"][w][f][d] for w in widths}
            for k, chords in branches.items():
                for chord in reverse_work(chords, floor):
                    lo, hi, v, _, _, through = chord
                    hi = min(hi, horizon)
                    if lo >= hi:
                        continue
                    for w in widths:
                        hit = first_on_chord(*allowed[w][k], lo, hi, v == floor)
                        if hit is not None:
                            q, included = hit
                            best[w] = max(best[w], (work_at(chord, q), included))
                            totals["eligible_raw_chords"] += 1
                        card = saved[w]
                        if card["removed"] != [k] or Q(card["first_Ah"]) >= deadline:
                            continue
                        for mark, key in (("first_Ah", "supremum_Wh"), ("witness_Ah", "witness_gain_Wh")):
                            q = Q(card[mark])
                            if not lo <= q < hi:
                                continue
                            if mark == "witness_Ah" or card["attained"]:
                                check((q > lo or v > floor) and curves[k].available(q, low, low + 2 * Q(w)),
                                      "recorded witness is a realizable first cutoff")
                            else:
                                check(hit == (q, False), "one-sided limit of realizable first cutoffs")
                            check(work_at(chord, q) == Q(card[key]) and through == Q(card["through_Ah"]),
                                  "independent witness work and floor trip")
                            found[w].add(mark)
            for w in widths:
                card = saved[w]
                amount, attained = best[w]
                check(amount == Q(card["supremum_Wh"]) and attained == card["attained"],
                      f"sharp upper work and attainment {row_id(row)} {w} {f} {d}")
                first, witness = Q(card["first_Ah"]), Q(card["witness_Ah"])
                check((first == witness) == attained and first <= witness <= deadline, "witness and extremum ordering")
                if first == deadline:
                    check(card["removed"] == forced and amount == dead_gain == Q(card["witness_gain_Wh"]) and
                          dead_stop == Q(card["through_Ah"]), "exact simultaneous deadline witness")
                else:
                    check(found[w] == {"first_Ah", "witness_Ah"}, "both winner and nearby witness were checked")
                guard = old["by_error_V"][w]["arms"][f][d]
                label = prior["by_bias_V"][w]["drops_V"][d]["floors_V"][f]["label"]
                check(card["prior_paired_bounds_Wh"] == guard["paired_gain_Wh"] and card["headroom_label"] == label and
                      Q(card["best_corner_Wh"]) == max(Q(guard[k]) for k in ("early_corner_gain_Wh", "late_corner_gain_Wh")) and
                      (amount == 0) == (label == "zero_gain"), "frozen parent bound and sign parity")
                totals["audited_arms"] += 1
                totals["unattained_checks"] += not attained


def audit_summary(result, plan):
    for w, f, d in settings(plan):
        rows = [r["by_bias_V"][w][f][d] for r in result["cases"]]
        a = [Q(r["supremum_Wh"]) for r in rows]
        b = [Q(r["prior_paired_bounds_Wh"][1]) for r in rows]
        delta = [p - q for p, q in zip(b, a, strict=True)]
        check(all(Q(r["prior_paired_bounds_Wh"][0]) <= Q(r["best_corner_Wh"]) <= q <= p
                  for r, p, q in zip(rows, b, a, strict=True)), "paired enclosure and corner inclusion")
        expected = {"mean_supremum_Wh": str(sum(a) / len(a)), "mean_prior_upper_Wh": str(sum(b) / len(b)),
                    "mean_upper_reduction_Wh": str(sum(delta) / len(delta)), "largest_upper_reduction_Wh": str(max(delta)),
                    "tightened": sum(x > 0 for x in delta), "positive": sum(x > 0 for x in a),
                    "strictly_above_early_and_late_corners": sum(x > Q(r["best_corner_Wh"]) for x, r in zip(a, rows, strict=True)),
                    "unattained": sum(not r["attained"] for r in rows)}
        check(expected == result["summary"][w][f][d], "independent rollup")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    frozen(plan, args.freeze_sha256)
    series, _, old, prior = bind(plan)
    check(read(HERE / "results/first-attempt.json") == {"exclusive": True, "freeze_sha256": args.freeze_sha256},
          "same first-attempt marker")
    roster, samples = raw_conditions(series.RAW)
    path_ = HERE / "results/study.json"
    result = read(path_)
    check(result["study"] == plan["version"] and result["freeze_sha256"] == args.freeze_sha256 and
          set(map(row_id, result["cases"])) == roster.keys(), "same study, pin and complete raw roster")
    totals = {"audited_arms": 0, "eligible_raw_chords": 0, "unattained_checks": 0}
    for row, before, head in zip(result["cases"], old["cases"], prior["cases"], strict=True):
        check(row_id(row) == row_id(before) == row_id(head), "same registered string order")
        audit_scenarios(roster[row_id(row)], row, before, head, plan, totals)
    audit_summary(result, plan)
    check(totals["audited_arms"] == 288, "complete arm roster")
    print(json.dumps({"status": "PASS", "raw_samples": samples, "study_sha256": digest(path_), **totals}, sort_keys=True))


if __name__ == "__main__":
    main()
