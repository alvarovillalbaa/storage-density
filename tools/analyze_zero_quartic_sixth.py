"""Exact boundary/curve tables and outward positive-sixth-order displays."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/zero-quartic-sixth-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));import sixth_records as record
import sixth_audit as domain
FREEZE='3e87904900b4230d134a2b6e4d68cf6550cb4f8ad957d5fb2351ea8ede5df5a5'
COLUMNS={
 'zero-quartic-sixth-boundaries.csv':['boundary_id','w','side','q_lower','q_upper','mean_lower','mean_upper','b_lower','b_upper','d_lower','d_upper','e_lower','e_upper','sixth_lower','sixth_upper','quartic_lower','quartic_upper','classification'],
 'zero-quartic-sixth-trials.csv':['boundary_id','amplitude_step','amplitude','second_amplitude_lower','second_amplitude_upper','third_amplitude_lower','third_amplitude_upper','rho_bound','energy_lower','energy_upper','scaled_energy_lower','scaled_energy_upper','status'],
 'zero-quartic-sixth-interactions.csv':['w','parent_status','boundary_views']}
def outward(value,upper=False,places=12):
    x=Q(value)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)
def analyze():
    p=record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json');counts=domain.verify(report,p,FREEZE)
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['counts']==counts and audit['summary']==report['counts']
    tables={n:[] for n in COLUMNS};examples=[];trial_examples=[]
    for row in report['boundaries']:
        c=row['coefficients'];values=[row['boundary_id'],row['w'],row['side'],*row['q_interval'],*row['mean_interval'],*c['b_interval'],*c['d_interval'],*c['e_interval'],*c['sixth_interval'],*c['quartic_interval'],row['classification']]
        name='zero-quartic-sixth-boundaries.csv';tables[name].append(dict(zip(COLUMNS[name],values,strict=True)))
        examples.append({'boundary_id':row['boundary_id'],'w':row['w'],'side':row['side'],'mean_lower_outward':outward(row['mean_interval'][0]),'mean_upper_outward':outward(row['mean_interval'][1],True),
            'b_lower_outward':outward(c['b_interval'][0]),'b_upper_outward':outward(c['b_interval'][1],True),'sixth_lower_outward':outward(c['sixth_interval'][0]),'sixth_upper_outward':outward(c['sixth_interval'][1],True)})
        for trial in row['trials']:
            name='zero-quartic-sixth-trials.csv';values=[row['boundary_id'],trial['amplitude_step'],trial['amplitude'],*trial['second_amplitude_interval'],*trial['third_amplitude_interval'],trial['rho_bound'],*trial['energy_interval'],*trial['scaled_energy_interval'],trial['status']];tables[name].append(dict(zip(COLUMNS[name],values,strict=True)))
            trial_examples.append({'boundary_id':row['boundary_id'],'amplitude_step':trial['amplitude_step'],'amplitude':trial['amplitude'],
                'energy_lower_outward':outward(trial['energy_interval'][0],places=45),'energy_upper_outward':outward(trial['energy_interval'][1],True,places=45),
                'scaled_lower_outward':outward(trial['scaled_energy_interval'][0]),'scaled_upper_outward':outward(trial['scaled_energy_interval'][1],True),'status':trial['status']})
    name='zero-quartic-sixth-interactions.csv';tables[name]=[{k:r[k] for k in COLUMNS[name]} for r in report['interactions']]
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},'counts':report['counts'],'audit_counts':counts,
        'examples':examples,'trial_examples':trial_examples,'global_positivity_Bernstein_coefficients':report['proof']['Bernstein_coefficients_on_t_equals_4q'],'source_state_payload_sha256':report['source_state_payload_sha256'],
        'CSV':{n:{'sha256':hashlib.sha256(v).hexdigest(),'data_rows':len(tables[n])} for n,v in payloads.items()},'old_global_critical_intervals_changed':False,'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads
def main(check):
    result,_,payloads=analyze();payloads['zero-quartic-sixth-analysis.json']=record.encoded(result)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':result['counts'],'examples':result['examples'],'trial_examples':result['trial_examples'][:3],'CSV':result['CSV']})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
