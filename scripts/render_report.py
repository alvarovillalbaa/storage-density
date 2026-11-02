"""Deterministic comparison table and SVG from retained outcomes."""

import csv
from html import escape
import io

from storage_density.cli import load
from scripts.study import ROOT


def artifacts():
    study = load(ROOT / "results/main/study.json")
    stream = io.StringIO(newline="")
    fields = ["block", "duty_id", "design_id", "status", "useful_Wh_kg", "useful_Wh_L", "unmet_Wh", "max_pack_C", "modeled_retention", "round_trip_efficiency", "reasons"]
    writer = csv.DictWriter(stream, fields, lineterminator="\n"); writer.writeheader()
    blocks = {"development": study["development"], "holdout": study["holdout"], **study["sensitivity"], **study["stresses"]}
    for block, comparison in blocks.items():
        for row in comparison["rows"]:
            m, a = row.get("metrics", {}), row.get("accounting", {})
            writer.writerow({"block": block, "duty_id": row["duty_id"], "design_id": row["design_id"], "status": row["status"],
                "useful_Wh_kg": m.get("useful_Wh_kg"), "useful_Wh_L": m.get("useful_Wh_L"), "unmet_Wh": a.get("unmet_Wh"),
                "max_pack_C": m.get("maximum_pack_temperature_C"), "modeled_retention": m.get("modeled_retention"),
                "round_trip_efficiency": m.get("round_trip_efficiency"), "reasons": ";".join(row["reasons"])})
    rows = [r for r in study["holdout"]["rows"] if "continuous" in r["duty_id"]]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="470" viewBox="0 0 760 470">',
        '<rect width="760" height="470" fill="white"/>', '<g font-family="sans-serif" fill="#182431">',
        '<text x="28" y="28" font-size="18">EN-02: invented continuous-duty pack sensitivity</text>',
        '<text x="28" y="51" font-size="12">Circle: feasible; cross: infeasible. Zero measured specimens.</text>',
        '<path d="M80 80V400H710" stroke="#182431" fill="none"/>',
        '<text x="265" y="448">Useful energy per installed mass (Wh/kg)</text>',
        '<text x="15" y="300" transform="rotate(-90 15 300)">Useful energy per pack volume (Wh/L)</text>']
    for x in [0, 20, 40, 60, 80, 100]:
        sx = 80 + x * 5.7
        svg.append(f'<text x="{sx:.1f}" y="420" font-size="11">{x}</text>')
    for y in [0, 20, 40, 60, 80, 100]:
        sy = 400 - y * 2.8
        svg.append(f'<text x="48" y="{sy:.1f}" font-size="11">{y}</text>')
    for row in rows:
        x = 80 + row["metrics"]["useful_Wh_kg"] * 5.7
        y = 400 - row["metrics"]["useful_Wh_L"] * 2.8
        title = escape(row["design_id"] + ": " + row["status"])
        color = "#156e68" if row["design_id"].startswith("B") else "#95531b"
        if row["status"] == "feasible":
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" opacity="0.7"><title>{title}</title></circle>')
        else:
            svg.append(f'<path d="M{x-4:.2f} {y-4:.2f}l8 8m-8 0l8 -8" stroke="#be2640"><title>{title}</title></path>')
    svg.extend(['</g>', '</svg>'])
    return {"reports/comparison.csv": stream.getvalue().encode(), "reports/pareto.svg": ("\n".join(svg) + "\n").encode()}


if __name__ == "__main__":
    for name, data in artifacts().items():
        target = ROOT / name; target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.read_bytes() != data:
            raise ValueError("Refusing to replace retained report: " + name)
        target.write_bytes(data)
