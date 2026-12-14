"""Reuse the original frozen integrity gate; no request entry point."""
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().parents[1]/'gitt-thermal-intake-v1/acquire.py'
spec = importlib.util.spec_from_file_location('_gti_original_archive_gate', path)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
archive_gate = original.archive_gate
