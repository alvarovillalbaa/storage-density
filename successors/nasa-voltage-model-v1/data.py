"""Phase-scoped access to pinned source files;no Capacity-derived features."""
import hashlib
import importlib.util
import math
from pathlib import Path
import zipfile

PARENT=Path(__file__).resolve().parent.parent/'nasa-discharge-intake-v1.0.1'
spec=importlib.util.spec_from_file_location('voltage_frozen_mat5',PARENT/'mat5.py')
# dataclasses resolves its defining module while the class is constructed.
import sys
mat5=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mat5;spec.loader.exec_module(mat5)

def load_cell(cell,allowed,access):
    if cell not in allowed:raise ValueError('cell outside the phase source allowlist')
    with zipfile.ZipFile(PARENT/'source/selected-package.zip') as z:
        info=z.getinfo(cell+'.mat')
        if info.file_size>4194304:raise ValueError('source member budget exceeded')
        raw=z.read(info)
    access.append({'cell_id':cell,'member_sha256':hashlib.sha256(raw).hexdigest()})
    root=mat5.read(raw)
    if set(root)!={cell}:raise ValueError('source root/cell identity differs')
    operations=root[cell].value[0]['cycle'].value
    if len(operations)>1024:raise ValueError('source operation budget exceeded')
    records=[]
    for index,op in enumerate(operations,1):
        if op['type'].value!='discharge':continue
        d=op['data'].value[0];names=('Time','Voltage_measured','Current_measured','Temperature_measured');values={k:d[k].value for k in names};n=len(values['Time'])
        if n<2 or n>100000 or any(len(v)!=n or any(not math.isfinite(x) for x in v) for v in values.values()) or any(d[k].imaginary for k in names) or any(b<=a for a,b in zip(values['Time'],values['Time'][1:])):raise ValueError('complete finite monotone source discharge required:'+cell+'/'+str(index))
        t,v=values['Time'],values['Voltage_measured'];fingerprint=hashlib.sha256(('\n'.join(float(a).hex()+','+float(b).hex() for a,b in zip(t,v))+'\n').encode()).hexdigest()
        records.append({'cell_id':cell,'operation_index':index,'discharge_index':len(records)+1,'t':t,'v':v,'i':[-x for x in values['Current_measured']],'temperature':values['Temperature_measured'],'voltage_time_sha256':fingerprint})
    if not records:raise ValueError('no source discharges')
    return {'cell_id':cell,'member_sha256':access[-1]['member_sha256'],'operations':len(operations),'records':records}

def metadata(cell):
    return {'cell_id':cell['cell_id'],'member_sha256':cell['member_sha256'],'operations':cell['operations'],'discharges':len(cell['records']),'recorded_samples':sum(len(r['t']) for r in cell['records']),'records':[{'operation_index':r['operation_index'],'discharge_index':r['discharge_index'],'recorded_samples':len(r['t']),'voltage_time_sha256':r['voltage_time_sha256']} for r in cell['records']]}
