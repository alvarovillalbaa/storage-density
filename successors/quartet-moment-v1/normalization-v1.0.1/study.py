"""Run the unchanged frozen algorithm with the corrected exact integer scale."""
from pathlib import Path
import runpy
import sys
import record

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if __name__ == '__main__':
    runpy.run_path(str(record.PARENT / 'study.py'), run_name='__main__')
