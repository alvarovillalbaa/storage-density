"""Read all admitted electrical samples and bind the reusable affine kernel."""
import csv
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import io
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'gitt-recovery-v1'
VERSION = 'en02/gitt-pulse/1.0.0'
PINS = {'freeze.json':'0636d77a71a050cc77db3c874958a43a5f3f5ed8212deb1f436267db82984fe8',
        'results/study.json':'c6c0934eb21608356a8b9d35a43c97a79b0b7eed6179da284f954914ad1e2da7',
        'results/audit.json':'51f0093b9c6b8dad19162ec83cf271882658c401a67227b434a07bc00d444109',
        'results/source-rows.csv.gz':'59b23dbb22723fda49c1cd347b3cdbad0b2c3f2ad1a3aa8f80d3e303f91f326c'}
KERNEL = HERE.parent/'sensor-affinity-v1'/'kernel.py'
KERNEL_SHA = '65c4f19cf3bd142d84bbccd8e854337c5b19224bb440aaa019c3a91360a68eed'
FIELDS = ['rest_label_minutes','source_row','time_s_hex','current_A_hex','voltage_V_hex']


def module(label,path):
    spec = importlib.util.spec_from_file_location(label,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


owner = module('_gitt_pulse_records',HERE.parent/'coexistence-brackets-v1'/'record.py')
load,write,sha,digest,encoded,need,child = owner.load,owner.write,owner.sha,owner.digest,owner.encoded,owner.need,owner.child


def checked(pin):
    path = HERE/'freeze.json'
    need(sha(path)==pin,'external freeze identity')
    lock = load(path)
    need(lock['version']==VERSION and lock['before_first_complete_matrix'] is True,'frozen stage')
    for base,files in [(HERE,lock['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            need(sha(child(base,n))==h,'bound file '+n)
    p = load(HERE/'protocol.json')
    need(p['version']==VERSION,'study protocol')
    return p


def floating(token):
    x = float.fromhex(token)
    need(math.isfinite(x) and x.hex()==token,'canonical binary64 decimal source')
    return Q(*x.as_integer_ratio())


def lexical(token):
    pattern = re.fullmatch(r'(-?)0x([01])\.([0-9a-f]{13}|0)p([+-]\d{1,4})',token)
    need(pattern is not None,'independent hexadecimal source grammar')
    sign,lead,tail,exponent = pattern.groups()
    shift = int(exponent)-4*len(tail)
    need(-1100<=shift<=1023,'binary64 exponent')
    a = int(lead+tail,16)
    return Q((-1 if sign else 1)*a)*Q(2)**shift


def source(p,independent=False):
    for n,h in PINS.items():
        need(sha(child(PARENT,n))==h,'accepted electrical source '+n)
    study,audit = [load(PARENT/f'results/{phase}.json') for phase in ('study','audit')]
    n = sum(p['source_rows_by_label'])
    need(study['status']==audit['status']=='PASS' and study['counts']['source_rows']==audit['source_rows']==n and
         study['counts']['source_numeric_cells']==audit['numeric_cells']==3*n and
         study['source_hex_CSV_gzip_sha256']==PINS['results/source-rows.csv.gz'],'accepted electrical cohort')
    with gzip.open(PARENT/'results/source-rows.csv.gz','rb') as f:
        raw = f.read(33554433)
    need(len(raw)<=33554432 and hashlib.sha256(raw).hexdigest()==study['source_hex_CSV_sha256'],'unaltered trace tape')
    table = csv.reader(io.StringIO(raw.decode('ascii'),newline=''))
    need(next(table)==FIELDS,'source tape schema')
    parse = lexical if independent else floating
    for label,count,inherited in zip(p['source_labels_min'],p['source_rows_by_label'],study['traces'],strict=True):
        last = None
        rows = []
        flag = str(label)
        need(inherited['rest_label_minutes']==label and inherited['rows']==count,'trace source identity')
        for idx in range(count):
            m,i,*values = next(table)
            need(m==flag and i==str(idx) and len(values)==3,'complete ordered source rows')
            t,current,v = map(parse,values)
            need(last is None or t>last,'strict ascending sample clock')
            rows.append((idx,t,current,v))
            last = t
        yield label,rows,inherited['sample_classes']['ACTIVE']
    need(next(table,None) is None,'no extra electrical source rows')


def header(pin,p):
    return {'status':'PASS','version':VERSION,'freeze_sha256':pin,'source_pins':PINS,'affine_kernel_sha256':KERNEL_SHA,
            'units':p['units'],'limits':p['limits'],'new_measurements':0,'physical_validation':False,
            'operating_authority':'none'}
