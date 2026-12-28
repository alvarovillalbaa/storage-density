"""Admit the published Maccor logs and recover the four full discharge steps."""

import csv
from hashlib import md5, sha256
import io
import math
from pathlib import Path
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
HEADER = [
    "Rec", "Cycle P", "Cycle C", "Step", "Test Time [s]", "Step Time [s]",
    "Capacity [Ah]", "Energy [Wh]", "Current [A]", "Voltage [V]", "Md", "ES",
    "DPT Time", "Temperature Cell [degC]", "Temperature Chamber [degC]",
]


class Discharge(NamedTuple):
    cell: str
    step: int
    rate: float
    expected_current: float
    trace: tuple
    chamber_c: tuple
    logged_energy_change_wh: float


def require(condition, message):
    if not condition:
        raise ValueError(message)


def decode(entry, plan):
    blob = (HERE / "source" / entry["filename"]).read_bytes()
    require(len(blob) == entry["bytes"] and md5(blob).hexdigest() == entry["publisher_md5"]
            and sha256(blob).hexdigest() == entry["sha256"], "pinned published source bytes and checksum")
    steps = plan["chen_discharge_steps"]
    cell_id = Path(entry["filename"]).stem.removeprefix("LGM50_cell")
    require(cell_id in plan["chen_cells"] and entry["filename"] == f"LGM50_cell{cell_id}.csv",
            "source cell identity")
    groups = {key: [] for key in steps}
    with io.StringIO(blob.decode("utf-8"), newline="") as stream:
        preamble = csv.reader(stream, strict=True)
        items = [next(preamble)[:2] for _ in range(13)]
        require(items[7] == ["C Rate", "5"] and items[2] == ["Tester", "Maccor #3"], "published cycler schema")
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames == HEADER, "published Maccor columns and units")
        for row in reader:
            step = row["Step"]
            if step not in steps:
                continue
            require(row["Md"] == "D" and row["Cycle P"] == "0"
                    and int(row["Cycle C"]) == steps[step]["cycle_c"], "full mode-D step and source cycle")
            t, v, i, c, e = (float(row[key]) for key in (
                "Step Time [s]", "Voltage [V]", "Current [A]", "Temperature Chamber [degC]", "Energy [Wh]"
            ))
            require(all(math.isfinite(a) for a in (t, v, i, c, e)) and t >= 0 and v > 0 and i > 0,
                    "finite step samples and positive discharge convention")
            groups[step].append((int(row["Rec"]), t, v, i, c, e))
    output = []
    for step, rows in groups.items():
        require(len(rows) > 1 and all(b[0] == a[0] + 1 for a, b in zip(rows, rows[1:])),
                "contiguous constant-current discharge stage")
        trace = tuple((t, v, i) for _, t, v, i, _, _ in rows)
        output.append(Discharge(cell_id, int(step), steps[step]["label_rate_c"], steps[step]["current_a"],
                                trace, tuple(c for _, _, _, _, c, _ in rows), rows[-1][-1] - rows[0][-1]))
    return output
