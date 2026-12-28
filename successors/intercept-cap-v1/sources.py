"""Reuse both pinned source parsers;do not acquire or duplicate source bodies."""
import sys
import types
import record
def parsers():
    path=record.PARENT/'sources.py'
    if record.sha(path)!=record.PINS['sources.py']: raise ValueError('source adapter identity')
    name='_cap_old_sources'
    if name not in sys.modules:
        obj=types.ModuleType(name); obj.__file__=str(path); sys.modules[name]=obj
        exec(compile(path.read_bytes(),str(path),'exec'),obj.__dict__)
    return sys.modules[name]
def primary(): return parsers().primary().source()
def secondary(): return parsers().secondary().source()
