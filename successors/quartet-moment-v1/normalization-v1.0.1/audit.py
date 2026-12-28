"""Run the independent unchanged audit with the same corrected exact scale."""
from pathlib import Path
import importlib.util
import runpy
import sys
import record

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if __name__ == '__main__':
    runpy.run_path(str(record.PARENT / 'audit.py'), run_name='__main__')
else:
    spec = importlib.util.spec_from_file_location('_qm_original_audit', record.PARENT / 'audit.py')
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    decide, verify = original.decide, original.verify
