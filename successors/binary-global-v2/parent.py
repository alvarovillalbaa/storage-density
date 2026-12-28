"""Load retained v1 arithmetic and source IO without copying frozen code."""
import importlib.util
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent.parent/'binary-global-v1'
sys.path.append(str(BASE))


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,BASE/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


old=module('en02_global_v1_bounds','bounds.py')
io=module('en02_global_v1_io','study.py')
from interval import I,J,D,LOW,HIGH,NEAR,entropy
