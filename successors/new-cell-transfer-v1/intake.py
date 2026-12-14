"""Retain every discharge and explicit invalid record from the frozen MAT tree."""

from collections import Counter
import hashlib
import math


def records_from_tree(tree,cell,p):
    if set(tree)!={cell}:raise ValueError('source root/cell identity differs')
    operations=tree[cell].value[0]['cycle'].value
    if not operations or len(operations)>p['maximum_source_operations_per_cell']:raise ValueError('operation budget/domain differs')
    records=[];invalid=[];counts=Counter();samples=0;ambients=[]
    for index,operation in enumerate(operations,1):
        kind=operation['type'].value;counts[kind]+=1
        if kind!='discharge':continue
        discharge=len(records)+len(invalid)+1
        try:
            channels=operation['data'].value[0];names=('Time','Voltage_measured','Current_measured','Temperature_measured');values={name:channels[name].value for name in names};n=len(values['Time'])
            if n<2 or n>p['maximum_samples_per_discharge'] or any(len(v)!=n or any(type(x) not in (int,float) or not math.isfinite(x) for x in v) for v in values.values()) or any(channels[name].imaginary for name in names):raise ValueError('paired finite real channels required')
            if any(b<=a for a,b in zip(values['Time'],values['Time'][1:])):raise ValueError('strict source chronology required')
            samples+=n
            if samples>p['maximum_decoded_samples_per_cell']:raise ValueError('decoded sample budget exceeded')
            ambient=operation['ambient_temperature'].value
            if not isinstance(ambient,list) or len(ambient)!=1 or not math.isfinite(ambient[0]):raise ValueError('one finite source ambient required')
            ambients.append(ambient[0]);t=values['Time'];v=values['Voltage_measured'];fingerprint=hashlib.sha256(('\n'.join(float(a).hex()+','+float(b).hex() for a,b in zip(t,v))+'\n').encode()).hexdigest()
            records.append({'cell_id':cell,'operation_index':index,'discharge_index':discharge,'t':t,'v':v,'i':[-x for x in values['Current_measured']],
                            'temperature':values['Temperature_measured'],'ambient_temperature_C':ambient[0],'voltage_time_sha256':fingerprint})
        except Exception as exc:invalid.append({'operation_index':index,'discharge_index':discharge,'retained_failure':type(exc).__name__+':'+str(exc)})
    return {'cell_id':cell,'records':records,'invalid_records':invalid,'operations':len(operations),'operation_counts':dict(sorted(counts.items())),
            'recorded_samples':sum(len(r['t']) for r in records),'discharges':counts['discharge'],'ambient_temperatures_C':sorted(set(ambients))}


def metadata(source):
    return {key:value for key,value in source.items() if key!='records'}|{'records':[{'operation_index':r['operation_index'],'discharge_index':r['discharge_index'],'samples':len(r['t']),
              'voltage_time_sha256':r['voltage_time_sha256'],'ambient_temperature_C':r['ambient_temperature_C']} for r in source['records']]}


def require_complete(source):
    if source['invalid_records'] or not source['records'] or len(source['records'])!=source['discharges']:raise ValueError('all source discharges required;invalid/empty records retained')
