"""Independent Decimal-token parsing and direct finite-tail reconstruction."""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction as F
import hashlib
import io
import record


def reconstruct(inputs):
    sources=[];traces=[];numeric_cells=0
    for spec in inputs['files']:
        path=record.HERE/spec['path'];raw=path.read_bytes();reader=csv.DictReader(io.StringIO(raw.decode('utf-8')))
        header=reader.fieldnames;assert header[0]=='Timestamp [h]' and len(header)==len(spec['SOC_nominal_percent'])+1
        socs=[]
        for key in header[1:]:
            assert key.startswith(spec['battery']+'_OCV_V_') and key.endswith('-SOC')
            socs.append(int(key.rsplit('_',1)[1][:-4]))
        assert set(socs)==set(spec['SOC_nominal_percent']) and len(socs)==len(set(socs))
        rows=list(reader);assert len(rows)==inputs['expected_rows_each']==1441 and all(set(r)==set(header) and None not in r.values() for r in rows)
        times=[F(Decimal(r[header[0]])) for r in rows];assert times[0]==0 and times[-1]==24 and all(a<b for a,b in zip(times,times[1:]))
        residual=max(abs(t-F(i,60)) for i,t in enumerate(times));assert residual<=F(inputs['nominal_clock_residual_tolerance_h_exact'])
        sources.append({'id':spec['id'],'path':spec['path'],'sha256':record.sha(path),'source_rows':len(rows),'voltage_columns':len(socs),'header':header,'clock_residual_h_exact':residual})
        numeric_cells+=len(rows)*len(header)
        for col,soc in zip(header[1:],socs,strict=True):
            values=[F(Decimal(r[col])) for r in rows];assert min(values)>0
            final=values[-1];anchors=[]
            for i in inputs['anchor_nominal_minutes']:
                error=values[i]-final
                anchors.append({'nominal_minute':i,'source_time_h_exact':times[i],'source_time_s_exact':times[i]*3600,'voltage_V_exact':values[i],
                    'delta_to_24h_V_exact':-error,'absolute_24h_reference_error_V_exact':abs(error),
                    'maximum_later_sample_24h_reference_error_V_exact':max(abs(v-final) for v in values[i:])})
            settling=[]
            for token in inputs['finite_endpoint_tolerances_V_exact']:
                epsilon=F(token);j=len(values)-1
                for k in range(len(values)-2,-1,-1):
                    if abs(values[k]-final)>epsilon:break
                    j=k
                bound=max(abs(v-final) for v in values[j:]);previous=None if j==0 else max(abs(v-final) for v in values[j-1:])
                assert bound<=epsilon and (previous is None or previous>epsilon)
                settling.append({'tolerance_V_exact':epsilon,'earliest_source_index':j,'nominal_minute':j,'source_time_h_exact':times[j],
                    'source_time_s_exact':times[j]*3600,'tail_maximum_error_V_exact':bound,'previous_tail_maximum_error_V_exact':previous})
            start=len(values)-1-inputs['last_window_nominal_minutes'];window=values[start:];ordered=sorted(window)
            trace={'id':spec['id']+':SOC:'+str(soc),'file_id':spec['id'],'battery':spec['battery'],'conditioning':spec['conditioning'],'SOC_nominal_percent':soc,
                'source_column':col,'samples':len(rows),'canonical_time_voltage_sha256':hashlib.sha256(record.encoded([[t,v] for t,v in zip(times,values,strict=True)])).hexdigest(),
                'first_voltage_V_exact':values[0],'last_voltage_V_exact':final,'full_record_change_V_exact':final-values[0],
                'minimum_voltage_V_exact':min(values),'maximum_voltage_V_exact':max(values),'anchors':anchors,'finite_record_settling':settling,
                'last_window':{'first_source_index':start,'samples':len(window),'first_time_h_exact':times[start],'last_time_h_exact':times[-1],
                    'net_change_V_exact':window[-1]-window[0],'range_V_exact':ordered[-1]-ordered[0],
                    'maximum_adjacent_change_V_exact':max(abs(window[i]-window[i-1]) for i in range(1,len(window)))}}
            traces.append(trace)
    pairs=[]
    for battery in ['BATT_001','BATT_002']:
        for c in sorted([t for t in traces if t['battery']==battery and t['conditioning']=='charge'],key=lambda t:t['SOC_nominal_percent']):
            matches=[t for t in traces if t['battery']==battery and t['conditioning']=='discharge' and t['SOC_nominal_percent']==c['SOC_nominal_percent']]
            if not matches:continue
            assert len(matches)==1;d=matches[0];gap=c['last_voltage_V_exact']-d['last_voltage_V_exact'];anchors=[]
            for ca,da in zip(c['anchors'],d['anchors'],strict=True):
                assert ca['nominal_minute']==da['nominal_minute'];diff=ca['voltage_V_exact']-da['voltage_V_exact']
                anchors.append({'nominal_minute':ca['nominal_minute'],'charge_time_h_exact':ca['source_time_h_exact'],'discharge_time_h_exact':da['source_time_h_exact'],
                    'charge_minus_discharge_V_exact':diff,'gap_change_from_24h_V_exact':diff-gap})
            pairs.append({'battery':battery,'SOC_nominal_percent':c['SOC_nominal_percent'],'charge_trace_id':c['id'],'discharge_trace_id':d['id'],
                'charge_minus_discharge_24h_V_exact':gap,'anchors':anchors})
    counts={'files':len(sources),'source_rows_across_files':sum(f['source_rows'] for f in sources),'voltage_traces':len(traces),
        'voltage_samples':sum(t['samples'] for t in traces),'trace_anchor_slots':sum(len(t['anchors']) for t in traces),
        'finite_record_settling_slots':sum(len(t['finite_record_settling']) for t in traces),'nominal_SOC_pairs':len(pairs),
        'paired_anchor_slots':sum(len(p['anchors']) for p in pairs),'publisher_battery_labels':2}
    return record.pack({'files':sources,'traces':traces,'nominal_SOC_pairs':pairs,'counts':counts}),numeric_cells


def verify(study,pin):
    record.checked(pin);inputs=record.load(record.HERE/'inputs.json');expected,cells=reconstruct(inputs)
    for key,value in expected.items():assert study[key]==value,key
    assert study['version']==record.VERSION and study['status']=='PASS' and study['freeze_sha256']==pin
    assert study['acquisition_sha256']==record.sha(record.HERE/'acquisition.json') and study['source_commit']=='ec8f3f3bc0898bb440432cb11a434250d6bcbb0c'
    assert study['Git_tree_chain']==record.tree_chain()
    assert all(study[k] is False for k in ['untouched_holdout','physical_serial_identity_authenticated','actual_SOC_or_stoichiometry_calibrated',
        'asymptotic_equilibrium_identified','intrinsic_thermodynamic_hysteresis_identified','regular_solution_material_parameters_fitted',
        'pack_energy_or_chemistry_ranking','physical_uncertainty_bounds'])
    assert study['new_primary_measurements']==0 and study['operating_authority']=='none'
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),
        'counts':expected['counts'],'source_numeric_cells_reconstructed':cells,'canonical_time_voltage_pairs_checked':expected['counts']['voltage_samples'],
        'primary_model_or_study_imported':False,'shared_IO_and_Git_source_integrity_checks':True,'independent_physical_source_validation':False,
        'arithmetic':'Separate Decimal token conversion,direct suffix scans,backward last-violation settling and matched-label nested joins;not physical metrology or asymptotic equilibrium.'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True)
    p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args();source=record.HERE/'results/study.json'
    assert record.sha(source)==a.study_sha256;obj=verify(record.load(source),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
