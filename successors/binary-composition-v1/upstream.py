"""Pinned v2 model/IO reuse;this stage does not replace its frozen modules."""
import importlib.util
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent.parent/'binary-global-v2'
sys.path.append(str(BASE))


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,BASE/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


previous=module('en02_composition_v2_bounds','bounds.py')
io=module('en02_composition_v2_io','study.py')
I=previous.I
partition=module('en02_composition_v2_reference','reference.py').partition
