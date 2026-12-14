"""Pinned source readers and accepted normalized witnesses reused in place."""
import importlib.util
import record


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def traces(independent=False):
    old = module('_profile_old_source_readers', record.OWNER / 'successors/positive-spectrum-v1/sources.py')
    return old.secondary().source() if independent else old.primary().source()


def parent():
    path = record.OWNER / 'successors/normalized-spectrum-v1/results/study.json'
    assert record.sha(path) == '25566a8d73aa3ad60a963fc71dbc600abb99b8b023c067d4fe7d3ed701c25f7d'
    return record.load(path)
