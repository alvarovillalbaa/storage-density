"""Reopen the parent history cohort and retain the original role denominators."""

from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
HISTORY = HERE.parent/'gitt-history-v1'
sys.path.insert(0, str(HISTORY))
import reader


def need(condition, message):
    if not condition:
        raise ValueError(message)


def cohorts(protocol, independent=False):
    pins = protocol['source_files_sha256']
    for name, pin in pins.items():
        need(reader.digest(OWNER/name)==pin, 'frozen history identity: '+name)
    parent_pin = pins['successors/gitt-history-v1/freeze.json']
    parent_protocol = reader.checked(parent_pin)
    report, audit = [reader.load(HISTORY/'results'/f'{role}.json') for role in ('study','audit')]
    need(report['status']==audit['status']=='PASS' and report['freeze_sha256']==audit['freeze_sha256']==parent_pin
         and report['counts']==audit['counts']==parent_protocol['source_cohort'], 'accepted parent history evidence')
    counts = Counter()
    for (_,_,old,active,rest,clocks), existing in zip(reader.source(independent), report['roles'], strict=True):
        meta = {k:v for k,v in old.items() if k!='screens'}
        need(all(existing[k]==v for k,v in meta.items()) and existing['preceding_pulses']==len(clocks),
             'same chronological source role')
        if meta['relaxation_window'] != protocol['relaxation_window']:
            continue
        for prior, screen in zip(old['screens'],existing['screens'],strict=True):
            key = prior['budget_V']
            need(key==screen['budget_V'] and prior['slope_mismatch']==screen['parent_slope_mismatch'],
                 'same budget and mismatch decision')
            if screen['parent_slope_mismatch'] and screen['unbounded_directional_exclusion']:
                need(screen['status']=='EXCLUDED' and active is not None and rest is not None, 'parent directional status')
                counts[key] += 1
                yield {**meta, 'budget_V':key, 'preceding_pulses':len(clocks)}, prior, active, rest, clocks
    need(dict(counts)==protocol['decisions_by_budget_V'], 'complete selected decision cohort')
