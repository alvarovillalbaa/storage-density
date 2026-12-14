"""Reuse exact pinned owner sources/arithmetic in place, without source copies."""
import importlib.util
from pathlib import Path
import record


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


sources = module('_normalized_old_sources', record.OWNER / 'successors/positive-spectrum-v1/sources.py')
kernel = module('_normalized_old_cover', record.OWNER / 'successors/continuum-dual-v1/kernel.py')
Tableau = module('_normalized_old_simplex', record.OWNER / 'successors/positive-spectrum-v1/simplex.py').Tableau


def primary():
    return sources.primary().source()


def secondary():
    return sources.secondary().source()


def parent():
    d = record.load(record.OWNER / 'successors/continuum-dual-v1/results/study.json')
    return {r['trace_id']: r for r in d['windows'] if r['window_id'] == 'full_0_24h'}
