"""Authenticate the original observations and attach earlier source pulse clocks."""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'gitt-shared-slope-v1'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def checked(pin):
    path = HERE/'freeze.json'
    if digest(path)!=pin:
        raise ValueError('freeze digest mismatch')
    freeze = load(path)
    for base, files in ((HERE,freeze['files_sha256']),(OWNER,freeze['source_files_sha256'])):
        for name, expected in files.items():
            if digest(base/name)!=expected:
                raise ValueError(f'changed frozen input: {name}')
    protocol = load(HERE/'protocol.json')
    if protocol['version']!=freeze['version'] or protocol['source_files_sha256']!=freeze['source_files_sha256']:
        raise ValueError('protocol identity mismatch')
    return protocol


@cache
def parent_modules():
    sys.path.insert(0,str(PARENT))
    try:
        return tuple(importlib.import_module(name) for name in ('data','kernel','audit'))
    finally:
        sys.path.pop(0)


@dataclass(frozen=True)
class Clock:
    start_lower: Q | None
    start_upper: Q
    stop_lower: Q
    stop_upper: Q

    def recentered(self, origin):
        start = self.start_lower-origin if self.start_lower is not None else None
        return Clock(start,self.start_upper-origin,self.stop_lower-origin,self.stop_upper-origin)


def source(independent=False):
    data,_,_ = parent_modules()
    p = load(PARENT/'protocol.json')
    result = load(PARENT/'results/study.json')
    audit = load(PARENT/'results/audit.json')
    if result['status']!=audit['status'] or audit['status']!='PASS' or result['counts']!=audit['counts']:
        raise ValueError('unaccepted isolated pulse report')
    previous = load(HERE.parent/'gitt-pulse-v1/results/study.json')
    indexed = {(role['rest_label_minutes'],role['pulse'],role['relaxation_window']):role
               for role in result['roles']}
    starts = {(r['rest_label_min'],r['pulse']):Q(r['first_active_time_s']) for r in previous['pulses']}
    histories = {}
    for label,n,windows in data.source(p,independent=independent):
        first_role = windows[0][0]
        number = first_role['pulse']
        origin = starts[label,number]
        prior = histories.setdefault(label,[])
        if number!=len(prior)+1:
            raise ValueError('pulse chronology')
        previous_edges = tuple(c.recentered(origin) for c in prior)
        outgoing = first_role['off_bounds_s_rel_first_active']
        if outgoing is None:
            raise ValueError('source pulse missing later sample')
        incoming = first_role['on_bounds_s_rel_first_active']
        start_min = origin+Q(incoming[0]) if incoming is not None else None
        stop_min,stop_max = (origin+Q(x) for x in outgoing)
        clock = Clock(start_min,origin,stop_min,stop_max)
        if (start_min is None and number!=1) or (number>1 and prior[-1].stop_upper>start_min):
            raise ValueError('nonoverlapping pulse clock brackets')
        if not origin<=stop_min<stop_max:
            raise ValueError('source interval order')
        prior.append(clock)
        for meta,active,rest in windows:
            key = label,number,meta['relaxation_window']
            old = indexed.pop(key)
            if {k:v for k,v in old.items() if k!='screens'}!=meta:
                raise ValueError('isolated study role differs from source')
            yield label,n,old,active,rest,previous_edges
    if indexed:
        raise ValueError('unmatched earlier role')
