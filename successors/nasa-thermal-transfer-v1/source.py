"""Open the two pinned archives through the existing bounded MAT reader."""

from hashlib import file_digest, sha256
import importlib.util
import json
from math import isfinite
from pathlib import Path
import sys
from typing import NamedTuple
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARSER = OWNER/'successors/nasa-discharge-intake-v1.0.1'


class Record(NamedTuple):
    cell: str
    operation: int
    time: list
    current: list
    temperature: list
    ambient: float


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream,'sha256').hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def module(name):
    spec = importlib.util.spec_from_file_location('_nasa_thermal_'+name,PARSER/f'{name}.py')
    imported = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = imported
    spec.loader.exec_module(imported)
    return imported


def source_pins(p):
    for file, sha in p['source_files_sha256'].items():
        need(digest(OWNER/file)==sha,f'accepted source identity for {file}')


def read_records(p, independent=False):
    source_pins(p)
    mat = module('mat5')
    decode = module('reference').values if independent else lambda node:node.value
    cases, identities = {}, {}
    for group, context in p['cohorts'].items():
        with ZipFile(OWNER/context['archive']) as container:
            for cell in context['cells']:
                info = container.getinfo(cell+'.mat')
                need(info.file_size <= 4*1024**2 and not info.flag_bits&1,'bounded source MAT member')
                raw = container.read(info)
                tree = mat.read(raw)
                need(tree.keys()=={cell}, 'source cell identity')
                operations = tree[cell].value[0]['cycle'].value
                need(len(operations)<=1024,'bounded operations')
                records = []
                tape = sha256()
                names = ('Time','Current_measured','Temperature_measured')
                for i,operation in enumerate(operations,1):
                    if operation['type'].value!='discharge':
                        continue
                    data = operation['data'].value[0]
                    nodes = [data[n] for n in names]
                    ambient_node = operation['ambient_temperature']
                    need(not any(x.imaginary for x in [*nodes,ambient_node]),'real channel data')
                    time,current,temp = [decode(x) for x in nodes]
                    ambient, = decode(ambient_node)
                    need(ambient==context['ambient_C'] and 2<=len(time)<=100000 and
                         len(time)==len(current)==len(temp) and all(isfinite(v) for a in (time,current,temp) for v in a) and
                         all(a<b for a,b in zip(time,time[1:])),'complete ordered discharge and same ambient')
                    tape.update(encoded([cell,i,float(ambient).hex()]))
                    for row in zip(time,current,temp,strict=True):
                        tape.update(encoded([float(value).hex() for value in row]))
                    records.append(Record(cell,i,time,current,temp,ambient))
                need(len(records)==context['records_per_cell'],'all registered discharges retained')
                identities[cell] = {'group':group,'source_ambient_C':context['ambient_C'],
                                    'member_sha256':sha256(raw).hexdigest(),'channels_sha256':tape.hexdigest(),
                                    'records':len(records),'samples':sum(len(r.time) for r in records)}
                cases[cell] = records
    return cases, identities
