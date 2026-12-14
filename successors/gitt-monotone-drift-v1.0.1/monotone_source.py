"""Admit the exact decisions and clocks used by the linear-drift study."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
LINEAR = HERE.parent/'gitt-voltage-drift-v1'
sys.path.insert(0, str(LINEAR))
from source import cohorts, need, reader
from drift import clip
from history import branch_coordinates, pulse_tails
from verify_history import bounds as history_bounds, tail_change

sys.path.remove(str(LINEAR))


def cases(protocol, independent=False):
    pins = protocol['source_files_sha256']
    for name, digest in pins.items():
        need(reader.digest(OWNER/name)==digest, f'frozen linear source: {name}')
    old = reader.load(LINEAR/'protocol.json')
    freeze = reader.load(LINEAR/'freeze.json')
    for filename, digest in freeze['files_sha256'].items():
        need(reader.digest(LINEAR/filename)==digest, f'frozen linear implementation: {filename}')
    study, audit = (reader.load(LINEAR/'results'/f'{role}.json') for role in ('study', 'audit'))
    need(study['status']==audit['status']=='PASS' and study['counts']==audit['counts'] and
         study['freeze_sha256']==audit['freeze_sha256']==pins['successors/gitt-voltage-drift-v1/freeze.json'],
         'accepted linear drift source')
    need(freeze['version']==old['version'] and freeze['source_files_sha256']==old['source_files_sha256'] and
         old['finite_history_ratios']==['0','1'] and study['counts']['decisions']==protocol['decisions'] and
         study['counts']['no_selected_finite_witness']==protocol['earlier_no_fit'], 'matched study design')
    history = reader.load(reader.HERE/'protocol.json')
    need(history['capped_tail_multiplier']==protocol['history_multiplier_intervals'][-1][-1],
         'same independent amplitude cap as the history study')
    support = {}
    measured = reader.load(reader.HERE/'results/study.json')
    for row in measured['roles']:
        for screen in row['screens']:
            key = (row['rest_label_minutes'],row['pulse'],row['relaxation_window'],screen['budget_V'])
            need(key not in support,'unique capped-history support')
            support[key] = screen['rest_outer']
    for case, recorded in zip(cohorts(old, independent), study['rows'], strict=True):
        meta, _, active, rest, clocks = case
        need(all(recorded[k]==v for k,v in meta.items()), 'same measured decision')
        key = tuple(meta[k] for k in ('rest_label_minutes','pulse','relaxation_window','budget_V'))
        yield meta, support[key], active, rest, clocks, recorded
