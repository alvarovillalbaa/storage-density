"""Open voltage from the same pinned MAT members as the thermal study."""

from hashlib import sha256
import importlib.util
import json
from math import isfinite
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'nasa-thermal-transfer-v1'


def require(condition, label):
    if not condition:
        raise ValueError(label)


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name,path)
    item = importlib.util.module_from_spec(spec)
    sys.modules[name] = item
    spec.loader.exec_module(item)
    return item


def bind(p):
    for name,sha in p['source_files_sha256'].items():
        require(digest(OWNER/name)==sha,f'unchanged bound file {name}')
    prior,audit = [load(PARENT/'results'/f'{name}.json') for name in ('study','audit')]
    require(prior['status']==audit['status']=='PASS' and prior['counts']==audit['counts'] and
            prior['freeze_sha256']==audit['freeze_sha256']==digest(PARENT/'freeze.json'),'accepted source cohort')
    thermal = module('cutoff_thermal_reader',PARENT/'source.py')
    previous = load(PARENT/'protocol.json')
    thermal.source_pins(previous)
    bundle = load(OWNER/'successors/new-cell-transfer-v1/models.json')
    for name,sha in bundle['producer_fit_sha256'].items():
        require(digest(OWNER/name)==sha,'exact frozen electrical coefficients')
    return thermal,previous,prior,bundle['models']


def reopen(thermal, previous, prior, independent=False):
    parser = thermal.module('mat5')
    decode = thermal.module('reference').values if independent else lambda node:node.value
    groups = {}
    for label, cohort in previous['cohorts'].items():
        with ZipFile(OWNER/cohort['archive']) as z:
            for cell in cohort['cells']:
                expected = prior['source_identity'][cell]
                info = z.getinfo(cell+'.mat')
                require(info.file_size<=4*1024**2 and not info.flag_bits&1,'bounded MAT member')
                raw = z.read(info)
                require(sha256(raw).hexdigest()==expected['member_sha256'],'unchanged source history')
                tree = parser.read(raw)
                require(set(tree)=={cell},'bound root cell')
                all_cycles = tree[cell].value[0]['cycle'].value
                require(0<len(all_cycles)<=1024,'bounded declared cycle history')
                tasks = []
                tape = sha256()
                for op, cycle in enumerate(all_cycles,1):
                    if cycle['type'].value!='discharge':
                        continue
                    data = cycle['data'].value[0]
                    columns = [data[name] for name in ('Time','Current_measured','Temperature_measured','Voltage_measured')]
                    room = cycle['ambient_temperature']
                    require(not any(n.imaginary for n in [*columns,room]),'all channels are real')
                    time,raw_current,temp,volt = [decode(node) for node in columns]
                    ambient, = decode(room)
                    require(ambient==cohort['ambient_C'] and ambient==expected['source_ambient_C'] and
                            2<=len(time)<=100000 and all(len(row)==len(time) for row in (raw_current,temp,volt)) and
                            all(isfinite(x) for row in (time,raw_current,temp,volt) for x in row) and
                            all(a<b for a,b in zip(time,time[1:])),'same finite ordered discharge')
                    tape.update(thermal.encoded([cell,op,float(ambient).hex()]))
                    for row in zip(time,raw_current,temp,strict=True):
                        tape.update(thermal.encoded([float(v).hex() for v in row]))
                    tasks.append({'operation_index':op,'t':time,'v':volt,'i':[-x for x in raw_current]})
                require(expected['group']==label and len(tasks)==expected['records']==cohort['records_per_cell'] and
                        sum(len(r['t']) for r in tasks)==expected['samples'] and
                        tape.hexdigest()==expected['channels_sha256'],'all bound time, current and temperature samples')
                groups[cell] = tasks
    return groups
