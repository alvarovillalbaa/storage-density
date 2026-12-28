"""Audit v1.0.1 normalizes archive workbook labels to numeric cell IDs."""

from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
from gzip import open as open_gzip
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "stanford-discharge-energy-v1" / "step5.csv.gz"
EPS = D("1e-48")


def check(condition, label):
    if not condition:
        raise ValueError(label)


class Trace:
    def __init__(self, samples):
        self.q, self.v, self.w = [D(0)], [samples[0][1]], [D(0)]
        for (t0, v0, i0), (t1, v1, i1) in zip(samples, samples[1:]):
            delta = -(t1 - t0) * (i1 + i0) / 7200
            check(delta > 0, "positive charge increment")
            self.q.append(self.q[-1] + delta)
            self.v.append(v1)
            self.w.append(self.w[-1] + delta * (v1 + v0) / 2)

    def at(self, q):
        i = bisect_right(self.q, q) - 1
        if self.q[i] == q:
            return self.v[i]
        return self.v[i] + (self.v[i + 1] - self.v[i]) * (q - self.q[i]) / (self.q[i + 1] - self.q[i])

    def work(self, q):
        i = bisect_right(self.q, q) - 1
        return self.w[i] + (self.at(q) + self.v[i]) * (q - self.q[i]) / 2

    def minimum(self, q):
        return min(self.at(q), *self.v[:bisect_right(self.q, q)])


def first_below(points, threshold):
    prior = None
    for q, v in points:
        if v <= threshold:
            if prior is None:
                return "initial_at_or_below", q
            last_q, last_v = prior
            return "crossed", q - (q - last_q) * (threshold - v) / (last_v - v)
        prior = q, v
    return "right_censored", None


def match(actual, expected, label):
    if actual is None or expected is None:
        check(actual is None and expected is None, label)
        return
    values = actual.split("/")
    value = D(values[0]) / D(values[1]) if len(values) == 2 else D(values[0])
    check(abs(value - expected) < EPS, label)


def main():
    plan = json.loads((HERE / "protocol.json").read_bytes())
    result = json.loads((HERE / "results/study.json").read_bytes())
    check(sha256(SOURCE.read_bytes()).hexdigest() == plan["projection_sha256"], "projection digest")
    with localcontext() as ctx:
        ctx.prec = 72
        traces = defaultdict(dict)
        samples = 0
        with open_gzip(SOURCE, "rt", encoding="ascii", newline="") as stream:
            for book, rows in groupby(csv.DictReader(stream), key=lambda r: r["workbook"]):
                model, label, rate, temp = book.removesuffix(".xlsx").split("_")
                check(label in {f"k{i}" for i in range(1, 7)}, "registered workbook cell label")
                cell = int(label[1:])
                group = traces[model, int(temp.removesuffix("degC")), int(rate.removesuffix("C"))]
                check(cell not in group, "unique workbook")
                data = [tuple(D(row[field]) for field in ("step_s", "voltage_v", "current_a")) for row in rows]
                samples += len(data)
                group[cell] = Trace(data)
        check(samples == 154170 and len(traces) == 12 and all(len(x) == 6 for x in traces.values()),
              "complete source projection")
        seen, primary = set(), []
        for row in result["cases"]:
            key = row["model"], row["ambient_C"], row["label_rate_C"]
            cells = traces[key]
            cutoff = D(row["cutoff_V"]) if "/" not in row["cutoff_V"] else (
                D(row["cutoff_V"].split("/")[0]) / D(row["cutoff_V"].split("/")[1]))
            check(cutoff in map(D, plan["cutoffs_V"]) and (*key, cutoff) not in seen, "unique registered row")
            seen.add((*key, cutoff))
            check(set(row["individual_endpoints"]) == set(map(str, cells)), "individual cell coverage")
            common_end = min(trace.q[-1] for trace in cells.values())
            match(row["common_support_Ah"], common_end, "common support")
            excursions = {}
            for cell, trace in cells.items():
                state, end = first_below(zip(trace.q, trace.v), cutoff)
                captured = row["individual_endpoints"][str(cell)]
                check(captured["state"] == state, "individual state")
                match(captured["stop_Ah"], end, "individual charge")
                match(captured["stop_Wh"], None if end is None else trace.work(end), "individual work")
                excursions[cell] = end

            observed = [q for q in excursions.values() if q is not None and q <= common_end]
            first = min(observed) if observed else None
            first_state = "right_censored" if first is None else "initial_at_or_below" if first == 0 else "crossed"
            grid = sorted({q for trace in cells.values() for q in trace.q if q < common_end} | {common_end})
            total_state, total = first_below(
                ((q, sum(t.at(q) for t in cells.values()) / 6) for q in grid), cutoff)
            arms = (("first_cell", first_state, first), ("total_voltage", total_state, total))
            observed_work = {}
            for arm, state, stop in arms:
                through = common_end if stop is None else stop
                captured = row[arm]
                check(captured["state"] == state, arm + " state")
                match(captured["stop_Ah"], stop, arm + " charge")
                match(captured["through_Ah"], through, arm + " supported charge")
                observed_work[arm] = sum(t.work(through) for t in cells.values())
                match(captured["through_Wh"], observed_work[arm], arm + " supported work")

            limits = [] if first is None else sorted(c for c, q in excursions.items() if q == first)
            check(row["first_cell"]["limiting_cells"] == limits, "limiting cells")
            match(row["first_cell"]["mean_voltage_at_stop_V"],
                  None if first is None else sum(t.at(first) for t in cells.values()) / 6, "voltage at first trip")
            through = common_end if total is None else total
            lows = {name: trace.minimum(through) for name, trace in cells.items()}
            check(set(row["total_voltage"]["lowest_individual_V"]) == set(map(str, lows)), "individual minimum coverage")
            for name, low in lows.items():
                match(row["total_voltage"]["lowest_individual_V"][str(name)], low, "individual minimum")
            match(row["total_voltage"]["lowest_cell_V"], min(lows.values()), "string minimum")
            below = sorted(c for c, v in lows.items() if cutoff - v > EPS)
            check(row["total_voltage"]["strictly_below_cells"] == below, "strict voltage excursion")

            separate = None if None in excursions.values() else sum(cells[c].work(q) for c, q in excursions.items())
            stranded = None if separate is None or first is None else separate - observed_work["first_cell"]
            match(row["standalone_sum_Wh"], separate, "standalone work")
            match(row["stranded_Wh"], stranded, "stranded work")
            match(row["stranded_fraction"], stranded / separate if stranded is not None and separate else None,
                  "stranded fraction")
            delay = None if first is None else through - first
            added = None if delay is None else observed_work["total_voltage"] - observed_work["first_cell"]
            match(row["observed_delay_Ah"], delay, "charge delay")
            match(row["observed_extra_Wh"], added, "added terminal work")
            coverage = "unavailable" if first is None else "observed_lower_bound" if total is None else "exact"
            positive = delay is not None and delay > EPS and bool(below)
            check(row["delay_coverage"] == coverage and row["positive_delay_with_below_threshold"] == positive,
                  "delay classification")
            if cutoff == D(plan["primary_cutoff_V"]):
                primary.append((positive, first_state, total_state))

    check(len(seen) == len(traces) * len(plan["cutoffs_V"]), "all registered rows")
    summary = result["primary"]
    check(summary["strings"] == len(primary)
          and summary["positive_delay_with_below_threshold"] == sum(p for p, _, _ in primary)
          and summary["initial_first_cell_trips"] == sum(s == "initial_at_or_below" for _, s, _ in primary)
          and summary["total_voltage_censored"] == sum(s == "right_censored" for _, _, s in primary),
          "primary classification")
    print(json.dumps({"status": "PASS", "audit_version": "1.0.1", "raw_samples": samples, "strings": len(traces),
                      "cutoff_cases": len(seen), "standalone_endpoints": len(seen) * 6,
                      "decimal_precision": 72, "numeric_tolerance": str(EPS)}))


if __name__ == "__main__":
    main()
