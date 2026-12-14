"""Check every known loss with literal limits and attaining curves."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

from run_single_drop import admitted_rests, compact, forecast, need, summarize
from audit_sampling import check_case, exhaustive_controls


def audit(plan, prior, source, dense, archived, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()), "same pinned GITT dropout study")
    designs = saved["designs"]
    end = plan["prefix_s"]
    settings = list(product(plan["early_windows_s"], plan["backups_s"]))
    for (early, backup), design in zip(settings, designs, strict=True):
        literal = [t for t in range(end+1) if t <= early or t % plan["stride_s"] == 0 or t == backup]
        need(design == {"early_s": early, "backup_s": backup, "times_s": literal}, "literal schedule and backup time")
    positions = {a["early_window_s"]: i for i, a in enumerate(archived["designs"])
                 if a["prefix_s"] == end and a["stride_s"] == plan["stride_s"]}
    horizon, error = prior["reference_s"], plan["reading_halfwidth_mV"]*1000
    target = prior["maximum_midpoint_error_mV"]*1000
    budgets = plan["discard_budgets"]
    counts = Counter()
    for (address, readings, final), baseline, previous, row in zip(admitted_rests(prior, source), dense["rests"],
                                                                  archived["rests"], saved["rests"], strict=True):
        need(all(row[k] == v for k, v in address.items()), "same source member and rest addresses")
        dense_arms, = [a["by_budget"] for a in baseline["forecasts"] if a["prefix_s"] == end]
        need(row["dense_excluded"] == (dense_arms["0"]["status"] == "prefix_excluded") and
             row["dense_precise"] == (dense_arms["2"]["status"] == "covered" and Q(dense_arms["2"]["widened_halfwidth_uV"]) <= target),
             "paired dense flags and precision")
        for design, entries in zip(designs, row["clocks"], strict=True):
            times = design["times_s"]
            need([cell["missing_s"] for cell in entries] == [None, *times], "every possible single dropout recorded once")
            for entry in entries:
                removed = entry["missing_s"]
                prefix = {t: readings[t] for t in times if t != removed}
                proof = forecast(prefix, error, horizon, budgets, final)
                check_case(proof, prefix, error, horizon, budgets, final, counts)
                need(compact(proof, removed) == entry, "literal proof establishes each published outcome")
                if removed is None and design["backup_s"] is None:
                    before = previous["cases"][positions[design["early_s"]]]
                    need(entry == compact(before, None), "same archived no-loss clock")
                counts["dropouts_checked" if removed is not None else "complete_clocks_checked"] += 1
        counts["source_rests_checked"] += 1
    need(counts["source_rests_checked"] == 200 and counts["dropouts_checked"] == 34800
         and counts["complete_clocks_checked"] == 800, "exact rest, deletion and no-loss census")
    need(summarize(designs, saved["rests"], target) == saved["summary"], "summaries match audited outcomes")
    counts["exhaustive_irregular_clock_controls"] = exhaustive_controls()
    return {"status": "PASS", "counts": counts}
