"""Open the frozen electrical observations and recover registered sample windows."""

from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
from itertools import groupby
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER/'successors/gitt-pulse-v1'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def inputs(pin):
    freeze_path = HERE/'freeze.json'
    if digest(freeze_path) != pin:
        raise ValueError('expected frozen study hash')
    freeze = load(freeze_path)
    for base, files in ((HERE,freeze['files_sha256']), (OWNER,freeze['source_files_sha256'])):
        for name, expected in files.items():
            if digest(base/name) != expected:
                raise ValueError(f'changed bound input: {name}')
    protocol = load(HERE/'protocol.json')
    if (freeze['version'] != protocol['version'] or
            freeze['source_files_sha256'] != protocol['source_files_sha256']):
        raise ValueError('freeze and protocol mismatch')
    return protocol


@dataclass(frozen=True)
class Branch:
    samples: tuple
    # Each clock pair is (on time a, off time b), relative to the first active sample.
    extremes: tuple
    midpoint: tuple
    recovering: bool


def choose(rows, first, last):
    zero = rows[0][1]
    return [row for row in rows if first <= row[1]-zero <= last] if rows[-1][1]-zero >= last else []


def run_ranges(rows, threshold, previous, independent):
    if independent:
        start = None
        ranges = []
        for index, _, current, _ in rows:
            if abs(current) >= threshold:
                if start is None:
                    start = index
            elif start is not None:
                ranges.append((start,index))
                start = None
        if start is not None:
            ranges.append((start,len(rows)))
    else:
        ranges = []
        for active, group in groupby(rows, key=lambda row: abs(row[2]) >= threshold):
            if active:
                core = list(group)
                ranges.append((core[0][0], core[-1][0]+1))
    if ranges != [(p['source_first'],p['source_last']+1) for p in previous]:
        raise ValueError('active core disagreement with parent')
    return ranges


def source(protocol, independent=False):
    spec = importlib.util.spec_from_file_location('_pulse_source', PARENT/'record.py')
    decoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decoder)
    prior_protocol = load(PARENT/'protocol.json')
    parent = load(PARENT/'results/study.json')
    if protocol['active_threshold_A'] != prior_protocol['active_abs_current_min_A']:
        raise ValueError('frozen threshold differs from parent')
    groups = {label: [] for label in prior_protocol['source_labels_min']}
    for row in parent['pulses']:
        groups[row['rest_label_min']].append(row)
    threshold = Q(protocol['active_threshold_A'])
    tolerance = Q(protocol['near_nominal_current_tolerance_A'])
    for label, rows, n_active in decoder.source(prior_protocol, independent=independent):
        windows = groups[label]
        ranges = run_ranges(rows, threshold, windows, independent)
        if len(ranges) != 38 or sum(stop-start for start,stop in ranges) != n_active:
            raise ValueError('active cohort mismatch')
        for i, (start,end) in enumerate(ranges):
            rest_end = ranges[i+1][0] if i+1 < len(ranges) else len(rows)
            core, rest = rows[start:end], rows[end:rest_end]
            case_base = {'rest_label_minutes': label, 'pulse': i+1,
                         'active_core_rows': [start,end-1], 'active_core_nominal': all(abs(r[2]+1)<=tolerance for r in core),
                         'rest_core_rows': [end,rest_end-1] if rest else None}
            t0 = core[0][1]
            active = choose(core, *protocol['active_window_s'])
            a_edges = (rows[start-1][1]-t0,Q(0)) if start else None
            b_edges = (core[-1][1]-t0,rest[0][1]-t0) if rest else None
            observed = next(w for w in windows[i]['windows'] if w['window'] == '10-30')
            if (a_edges is not None and -a_edges[0] != Q(windows[i]['delta_upper_s'])) or (
                observed['status']=='EVALUATED' and observed['source_rows'] != [active[0][0],active[-1][0]]
            ):
                raise ValueError('active source-clock evidence disagreement')
            roles = []
            for name, limits in protocol['relaxation_windows_s'].items():
                after = choose(rest,*limits) if rest else []
                status = 'MISSING_ONSET' if a_edges is None else 'ACTIVE_WINDOW_UNAVAILABLE' if len(active)<3 else (
                    'REST_WINDOW_UNAVAILABLE' if len(after)<3 else 'EVALUATED')
                metadata = {**case_base, 'relaxation_window':name, 'status':status,
                            'active_samples': len(active), 'relaxation_samples': len(after),
                            'active_window_rows': [active[0][0],active[-1][0]] if active else None,
                            'relaxation_window_rows': [after[0][0],after[-1][0]] if after else None,
                            'on_bounds_s_rel_first_active': list(map(str,a_edges)) if a_edges else None,
                            'off_bounds_s_rel_first_active': list(map(str,b_edges)) if b_edges else None,
                            'active_window_nominal': bool(active) and all(abs(r[2]+1)<=tolerance for r in active),
                            'relaxation_window_near_zero': bool(after) and all(abs(r[2])<=tolerance for r in after)}
                recovery = loaded = None
                if status == 'EVALUATED':
                    a_lo,a_hi = a_edges
                    b_lo,b_hi = b_edges
                    if not a_lo < a_hi < b_lo < b_hi:
                        raise ValueError('positive disjoint switch intervals required')
                    center = ((a_lo+a_hi)/2,(b_lo+b_hi)/2)
                    loaded = Branch(tuple((j,t-t0,v) for j,t,_,v in active),
                                    ((a_lo,b_lo),(a_hi,b_hi)), center, False)
                    recovery = Branch(tuple((j,t-t0,v) for j,t,_,v in reversed(after)),
                                      ((a_hi,b_lo),(a_lo,b_hi)), center, True)
                roles.append((metadata,loaded,recovery))
            yield label, len(rows), roles
