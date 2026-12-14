"""Reuse pinned old source parsers and accepted certificates in place."""
import importlib.util
from pathlib import Path
PARENT=Path(__file__).resolve().parents[1]/'positive-spectrum-v1'
spec=importlib.util.spec_from_file_location('_continuum_parent_sources',PARENT/'sources.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)


def primary():return old.primary().source()
def secondary():return old.secondary().source()
def shape():return old.shape()
