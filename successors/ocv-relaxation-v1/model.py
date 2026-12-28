"""Exact source-point finite-rest descriptors; no equilibrium extrapolation."""
import csv
from fractions import Fraction as Q
import hashlib
import io
import re
import record

NUMBER=re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z')

def parse(raw,spec,inputs):
    if not 0<len(raw)<=131072:raise ValueError('bounded source body')
    reader=csv.reader(io.StringIO(raw.decode('utf-8')));header=next(reader)
    if len(header)!=len(spec['SOC_nominal_percent'])+1 or header[0]!='Timestamp [h]':raise ValueError('declared source columns')
    socs=[]
    for col in header[1:]:
        m=re.fullmatch(re.escape(spec['battery'])+r'_OCV_V_([0-9]+)-SOC',col)
        if m is None:raise ValueError('battery/SOC source column')
        socs.append(int(m.group(1)))
    if len(set(socs))!=len(socs) or set(socs)!=set(spec['SOC_nominal_percent']):raise ValueError('complete SOC inventory')
    times=[];columns=[[] for _ in socs]
    for cells in reader:
        if len(cells)!=len(header):raise ValueError('complete numeric source row')
        if not all(NUMBER.fullmatch(c) for c in cells):raise ValueError('decimal source token grammar')
        try:values=list(map(Q,cells))
        except (ValueError,ZeroDivisionError):raise ValueError('finite numeric source tokens') from None
        if values[0]<0 or times and values[0]<=times[-1] or any(v<=0 for v in values[1:]):raise ValueError('ordered clock and positive voltage')
        times.append(values[0])
        for vals,v in zip(columns,values[1:],strict=True):vals.append(v)
    if len(times)!=inputs['expected_rows_each'] or times[0]!=0 or times[-1]!=24:raise ValueError('complete finite source horizon')
    residual=max(abs(t-Q(i,60)) for i,t in enumerate(times))
    if residual>Q(inputs['nominal_clock_residual_tolerance_h_exact']):raise ValueError('printed clock coordinate consistency')
    return {'header':header,'SOC_columns':socs,'times':times,'columns':columns,'clock_residual_h':residual}


def suffix_max_error(values):
    if not values:raise ValueError('nonempty voltage record')
    result=[Q(0)]*len(values);largest=Q(0)
    for i in range(len(values)-1,-1,-1):largest=max(largest,abs(values[i]-values[-1]));result[i]=largest
    return result


def settle(values,epsilon):
    if epsilon<0:raise ValueError('nonnegative endpoint tolerance')
    errors=suffix_max_error(values);first=next(i for i,e in enumerate(errors) if e<=epsilon)
    return first,errors[first],None if first==0 else errors[first-1]


def trace(spec,column,soc,times,values,inputs):
    tail=suffix_max_error(values);anchors=[]
    for i in inputs['anchor_nominal_minutes']:
        anchors.append({'nominal_minute':i,'source_time_h_exact':times[i],'source_time_s_exact':3600*times[i],'voltage_V_exact':values[i],
            'delta_to_24h_V_exact':values[-1]-values[i],'absolute_24h_reference_error_V_exact':abs(values[i]-values[-1]),
            'maximum_later_sample_24h_reference_error_V_exact':tail[i]})
    settling=[]
    for epsilon in map(Q,inputs['finite_endpoint_tolerances_V_exact']):
        i,bound,prior=settle(values,epsilon)
        settling.append({'tolerance_V_exact':epsilon,'earliest_source_index':i,'nominal_minute':i,'source_time_h_exact':times[i],
            'source_time_s_exact':3600*times[i],'tail_maximum_error_V_exact':bound,'previous_tail_maximum_error_V_exact':prior})
    start=len(values)-1-inputs['last_window_nominal_minutes'];window=values[start:]
    return {'id':spec['id']+':SOC:'+str(soc),'file_id':spec['id'],'battery':spec['battery'],'conditioning':spec['conditioning'],'SOC_nominal_percent':soc,
        'source_column':column,'samples':len(values),'canonical_time_voltage_sha256':hashlib.sha256(record.encoded(list(zip(times,values)))).hexdigest(),
        'first_voltage_V_exact':values[0],'last_voltage_V_exact':values[-1],'full_record_change_V_exact':values[-1]-values[0],
        'minimum_voltage_V_exact':min(values),'maximum_voltage_V_exact':max(values),'anchors':anchors,'finite_record_settling':settling,
        'last_window':{'first_source_index':start,'samples':len(window),'first_time_h_exact':times[start],'last_time_h_exact':times[-1],
            'net_change_V_exact':window[-1]-window[0],'range_V_exact':max(window)-min(window),
            'maximum_adjacent_change_V_exact':max(abs(b-a) for a,b in zip(window,window[1:]))}}


def build(inputs):
    files=[];traces=[]
    for spec in inputs['files']:
        p=record.HERE/spec['path'];parsed=parse(p.read_bytes(),spec,inputs)
        files.append({'id':spec['id'],'path':spec['path'],'sha256':record.sha(p),'source_rows':len(parsed['times']),
            'voltage_columns':len(parsed['columns']),'header':parsed['header'],'clock_residual_h_exact':parsed['clock_residual_h']})
        for col,soc,vals in zip(parsed['header'][1:],parsed['SOC_columns'],parsed['columns'],strict=True):
            traces.append(trace(spec,col,soc,parsed['times'],vals,inputs))
    pairs=[]
    for battery in ['BATT_001','BATT_002']:
        charge={t['SOC_nominal_percent']:t for t in traces if t['battery']==battery and t['conditioning']=='charge'}
        discharge={t['SOC_nominal_percent']:t for t in traces if t['battery']==battery and t['conditioning']=='discharge'}
        for soc in sorted(set(charge)&set(discharge)):
            c,d=charge[soc],discharge[soc];last_gap=c['last_voltage_V_exact']-d['last_voltage_V_exact'];anchors=[]
            for ca,da in zip(c['anchors'],d['anchors'],strict=True):
                gap=ca['voltage_V_exact']-da['voltage_V_exact']
                anchors.append({'nominal_minute':ca['nominal_minute'],'charge_time_h_exact':ca['source_time_h_exact'],'discharge_time_h_exact':da['source_time_h_exact'],
                    'charge_minus_discharge_V_exact':gap,'gap_change_from_24h_V_exact':gap-last_gap})
            pairs.append({'battery':battery,'SOC_nominal_percent':soc,'charge_trace_id':c['id'],'discharge_trace_id':d['id'],
                'charge_minus_discharge_24h_V_exact':last_gap,'anchors':anchors})
    return {'files':files,'traces':traces,'nominal_SOC_pairs':pairs,
        'counts':{'files':len(files),'source_rows_across_files':sum(f['source_rows'] for f in files),'voltage_traces':len(traces),
            'voltage_samples':sum(t['samples'] for t in traces),'trace_anchor_slots':sum(len(t['anchors']) for t in traces),
            'finite_record_settling_slots':sum(len(t['finite_record_settling']) for t in traces),'nominal_SOC_pairs':len(pairs),
            'paired_anchor_slots':sum(len(p['anchors']) for p in pairs),'publisher_battery_labels':2}}
