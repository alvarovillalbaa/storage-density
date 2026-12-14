"""Verify exact temperature sampling and global lower and upper bounds."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as Q
import gzip
from itertools import combinations, pairwise
import json

from run_minimax import OWNER, SOURCE, encode, identities, need, summarize


def literal_samples(plan, names):
    observed = defaultdict(list)
    for path in SOURCE:
        with gzip.open(OWNER / path, "rt", encoding="ascii") as stream:
            for record in csv.DictReader(stream):
                name = record["workbook"]
                need(name in names, "registered workbook")
                elapsed = Q(Decimal(record["step_s"]))
                surface = Q(Decimal(record["surface_c"]))
                observed[name].append((elapsed, surface))
    need(observed.keys() == names.keys(), "complete literal readback")
    grids, counts = {}, Counter()
    for name, tape in observed.items():
        counts["archive_rows"] += len(tape)
        need(all(a[0] < b[0] for a, b in pairwise(tape)), "ordered raw temperature tape")
        goals = [tape[0][0]+offset for offset in plan["times_s"]]
        grid = []
        cursor = 0
        for (a, v), (b, w) in pairwise(tape):
            while cursor < len(goals) and goals[cursor] <= b:
                time = goals[cursor]
                need(a <= time, "valid independent interpolation bracket")
                grid.append(((b-time)*v+(time-a)*w)/(b-a))
                cursor += 1
            if cursor == len(goals):
                break
        grids[name] = grid if cursor == len(goals) else None
    return grids, counts


def directed_certificate(grid, x):
    # Compute each geometric chord weight without the model's recurrence.
    rising, falling = [], []
    for i, j, k in combinations(range(len(grid)), 3):
        weight = Q(j-i, k-i) if x == 1 else (1-x**(j-i))/(1-x**(k-i))
        y = weight*grid[k]+(1-weight)*grid[i]
        signed = (grid[j]-y)/2
        if grid[k] < grid[i]:
            signed = -signed
        rising.append(signed)
        falling.append(-signed)
    return max(rising), max(falling)


def verify_fit(plan, row, grid):
    minimum, maximum = map(Q, row["minimum_error_K"])
    left, right = map(Q, row["retention_bracket"])
    x = Q(row["witness_retention"])
    a, b = map(Q, row["witness_coefficients"])
    need(0 <= left <= x <= right <= 1 and 0 <= minimum <= maximum
         and maximum-minimum <= Q(plan["error_enclosure_width_K"]), "valid narrow enclosure")
    p, q = directed_certificate(grid, left)
    u, v = directed_certificate(grid, right)
    if left == right == 0:
        need(p >= q and minimum == maximum == p, "increasing envelope excludes all higher retentions")
    elif left == right == 1:
        need(v >= u and minimum == maximum == v, "decreasing envelope excludes all lower retentions")
    else:
        need(right-left == Q(1, 2**plan["retention_bisection_steps"]) and q >= p and u >= v,
             "opposing directional constraints bracket the crossover")
        need(min(q, max(p, v), u) == minimum, "left tail, interior and right tail lower certificates")
    predicted = [a+b*i if x == 1 else a+b*(1-x**i)/(1-x) for i in range(len(grid))]
    need(max(abs(y-z) for y, z in zip(grid, predicted, strict=True)) == maximum,
         "independent explicit attaining prediction at the upper bound")
    need(Q(row["linear_error_K"]) == max(directed_certificate(grid, Q(1)))
         and Q(row["constant_error_K"]) == (max(grid)-min(grid))/2, "independent baseline errors")


def audit(plan, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()) and saved["times_s"] == plan["times_s"],
         "sealed time comparison")
    names = identities(plan)
    grids, counts = literal_samples(plan, names)
    need(saved["rows"].keys() == names.keys() and len(names) == 108, "all rate and temperature roles")
    checks = Counter()
    for name, row in saved["rows"].items():
        grid = grids[name]
        need(row["identity"] == list(names[name]) and row["grid_surface_C"] == json.loads(encode(grid)),
             "literal grid readback and identity")
        if grid is None:
            need(row["status"] == "support_short", "explicitly unsupported trace")
            counts["support_short"] += 1
            continue
        need(row["status"] == "bounded", "trace retained")
        verify_fit(plan, row, grid)
        counts["bounded"] += 1
        checks["temperature_grid_values"] += len(grid)
        checks["global_minimum_enclosures"] += 1
    need(saved["counts"] == dict(counts)
         and saved["summary"] == json.loads(encode(summarize(plan, saved["rows"]))),
         "all summarized outcomes reproduced")
    return {"status": "PASS", "counts": dict(counts), "checks": dict(checks)}
