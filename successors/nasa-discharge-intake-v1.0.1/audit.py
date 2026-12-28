"""Raw scalar decoding,complete source coverage and independent V/I quadrature."""
from collections import Counter,defaultdict
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import hashlib
import math
import mat5
import reference
import study

FIELDS=('Time','Voltage_measured','Current_measured','Temperature_measured','Current_load','Voltage_load')
def check(report,protocol):
    try:return _check(report,protocol)
    except (KeyError,ValueError,TypeError,ZeroDivisionError,IndexError) as exc:return {'status':'FAIL','checks':0,'errors':['Malformed source/report:'+type(exc).__name__+':'+str(exc)],'physical_validation':False}
def _check(report,protocol):
    errors=[];checks=0;scalars=0;comparisons=0;invalid=0;valid=0;samples=0;warnings=0;max_error=D(0);duplicates={k:defaultdict(list) for k in ['all_channel_fingerprint_sha256','voltage_time_fingerprint_sha256']};within=Counter()
    def require(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    require([c['cell_id'] for c in report['cases']]==protocol['cells'],'complete ordered selected cells')
    for key in ['model_or_parameters_fitted','untouched_confirmatory_holdout','model_voltage_energy_thermal_or_life_validated','physical_interpolation_accuracy_established','redistribution_license_established']:require(report[key] is False,'no promotion:'+key)
    require(report['new_laboratory_experiments']==0 and report['source_histories_newly_acquired']==2 and report['reserved_partition_quality_exposed'] is True and report['hardware_or_operating_authority']=='none','source and authority boundary')
    require(report['proof_limits']==protocol['limits'],'complete applicability limits')
    for case in report['cases']:
        cell=case['cell_id'];raw=study.cell_raw(cell);ops=mat5.read(raw)[cell].value[0]['cycle'].value
        require('retained_failure' not in case,cell+': source decode/capture completed')
        require(case['member_sha256']==study.sha(raw) and case['member_bytes']==len(raw),cell+': raw member binding')
        require(case['source_operations']==len(ops) and case['operation_counts']==dict(sorted(Counter(o['type'].value for o in ops).items())),cell+': complete operation history')
        require(case['role']==protocol['roles'][cell] and case['physical_validation'] is False and case['source_capacity_semantics_resolved'] is False and case['timezone_known'] is False and case['prior_physical_history_complete'] is False,cell+': source scope')
        indices=[j for j,o in enumerate(ops,1) if o['type'].value=='discharge'];require([r['operation_index'] for r in case['discharges']]==indices,cell+': complete discharge coverage')
        starts=[{'operation_index':j,'type':o['type'].value,'source_local_date_vector_exact':[str(F(v)) for v in reference.values(o['time'])]} for j,o in enumerate(ops,1)]
        require(case['operation_history']==starts,cell+': complete original source-local dates')
        order_issues=[j for j,r in enumerate(starts,1) if len(r['source_local_date_vector_exact'])!=6 or j>1 and tuple(map(F,r['source_local_date_vector_exact']))<tuple(map(F,starts[j-2]['source_local_date_vector_exact']))]
        require(case['source_date_order_issue_operation_indices']==order_issues,cell+': source order issues retained')
        for number,(index,row) in enumerate(zip(indices,case['discharges']),1):
            data=ops[index-1]['data'].value[0];label=cell+'/'+str(index);require(row['discharge_index']==number,label+': ordinal')
            require(row['source_local_date_vector_exact']==starts[index-1]['source_local_date_vector_exact'],label+': source-local start')
            require(row['source_ambient_C_exact']==[str(F(v)) for v in reference.values(ops[index-1]['ambient_temperature'])],label+': recorded ambient')
            values={k:reference.values(data[k]) for k in FIELDS if k in data};n=len(values.get('Time',[]));bad=set(values)!=set(FIELDS) or n<2 or any(len(v)!=n for v in values.values()) or any(not math.isfinite(x) for v in values.values() for x in v) or any(b<=a for a,b in zip(values.get('Time',[]),values.get('Time',[])[1:]));capacity=reference.values(data['Capacity']) if 'Capacity' in data else []
            bad=bad or len(capacity)!=1 or any(not math.isfinite(v) or v<=0 for v in capacity) or any(data[k].imaginary for k in FIELDS+('Capacity',) if k in data)
            for field,vals in values.items():
                original=data[field].value;require(len(original)==len(vals),label+': independent decoded length '+field)
                for a,b in zip(original,vals):scalars+=1;require(a==b or math.isnan(a) and math.isnan(b),label+': native-array scalar '+field)
            if bad:
                invalid+=1;require(row['status']=='INVALID_RECORDED_TRACE' and row['errors'],label+': invalid trace retained');continue
            valid+=1;samples+=n;require(row['status']=='RECORDED_CHANNELS_AUDITED' and row['recorded_samples']==n and not row['errors'],label+': auditable record')
            require(row['physical_validation'] is False and row['source_capacity_cutoff_semantics_resolved'] is False and row['sample_interpolation_is_physical_truth'] is False,label+': no scientific promotion')
            t,v=values['Time'],values['Voltage_measured'];cap=F(capacity[0]);require(F(row['source_capacity_Ah_exact'])==cap,label+': exact reported Capacity')
            require(F(row['source_cutoff_V_exact'])==F(protocol['source_cutoffs_V'][cell]),label+': declared source cutoff')
            tf=list(map(F,t));gaps=[b-a for a,b in zip(tf,tf[1:])];require(F(row['maximum_recorded_gap_s_exact'])==max(gaps) and F(row['minimum_recorded_gap_s_exact'])==min(gaps) and F(row['recorded_duration_s_exact'])==tf[-1]-tf[0],label+': recorded time support')
            warnings+=int(max(gaps)>F(protocol['sampling_gap_diagnostic_s']))
            for field,name in [('Voltage_measured','voltage_range_V_exact'),('Current_measured','measured_current_range_A_exact'),('Current_load','load_current_range_A_exact'),('Temperature_measured','temperature_range_C_exact')]:require(list(map(F,row[name]))==[F(min(values[field])),F(max(values[field]))],label+': full source range '+field)
            fingerprints={'all_channel_fingerprint_sha256':hashlib.sha256(('\n'.join(','.join(float(values[k][j]).hex() for k in FIELDS) for j in range(n))+'\n').encode()).hexdigest(),'voltage_time_fingerprint_sha256':hashlib.sha256(('\n'.join(float(t[j]).hex()+','+float(v[j]).hex() for j in range(n))+'\n').encode()).hexdigest()}
            for field,h in fingerprints.items():require(row[field]==h,label+': independent raw fingerprint');duplicates[field][h].append({'cell_id':cell,'discharge_index':number,'operation_index':index})
            for name,cutoff in [('whole_record',None),('first_2_7V','2.7'),('first_source_cutoff',protocol['source_cutoffs_V'][cell])]:
                result=row['ledgers'][name];a=reference.integrate(t,v,[-x for x in values['Current_measured']],cutoff);b=reference.integrate(t,v,values['Current_load'],cutoff)
                mapping=[('charge_Ah_exact',a['charge']),('terminal_energy_Wh_exact',a['energy']),('endpoint_power_trapezoid_Wh_exact',a['power_trapezoid']),('elapsed_s_exact',a['elapsed']),('load_current_charge_Ah_exact',b['charge']),('load_current_terminal_energy_Wh_exact',b['energy'])]
                with localcontext() as ctx:
                    ctx.prec=90
                    for field,value in mapping:
                        q=F(result[field]);difference=abs(D(q.numerator)/D(q.denominator)-value);max_error=max(max_error,difference);comparisons+=1;require(difference<=D(protocol['independent_absolute_tolerance']),label+': independent Simpson '+name+'/'+field)
                require(result['cutoff_reached']==a['reached'],label+': first crossing support '+name)
                require(F(result['charge_minus_source_capacity_relative_exact'])==F(result['charge_Ah_exact'])/cap-1 and F(result['load_charge_minus_source_capacity_relative_exact'])==F(result['load_current_charge_Ah_exact'])/cap-1,label+': retained source Capacity comparison '+name)
                within[name]+=int(abs(F(result['charge_minus_source_capacity_relative_exact']))<=F(protocol['capacity_relative_diagnostic_threshold']))
    expected={k:[{'sha256':h,'records':items,'cross_cell':len({r['cell_id'] for r in items})>1} for h,items in sorted(groups.items()) if len(items)>1] for k,groups in duplicates.items()};require(report['duplicate_groups']==expected,'all within/cross-cell complete-trace duplicates retained')
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'independently_decoded_scalars':scalars,'independent_integral_comparisons':comparisons,'maximum_absolute_integral_difference':str(max_error),'auditable_discharges':valid,'invalid_discharges_retained':invalid,'recorded_discharge_samples':samples,'traces_with_gap_above_diagnostic':warnings,'source_capacity_within_authored_1percent_diagnostic':dict(sorted(within.items())),'duplicate_groups':expected,'errors':errors,'source_capacity_semantics_resolved':False,'physical_model_validated':False,'independent_full_MAT_reader_used':False,'shared_trust':'MAT tree/field traversal and source units remain trusted;scalar decoding uses array.array instead of struct,and integral controls use Decimal Simpson instead of Fraction polynomial antiderivatives.','redistribution_license_established':False,'operating_authority':'none'}
