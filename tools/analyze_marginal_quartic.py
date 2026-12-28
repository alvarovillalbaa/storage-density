"""Exact full-cohort CSVs and outward local-boundary summaries."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/marginal-quartic-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));import quartic_records as record
import quartic_audit as domain
FREEZE='e6811d4c520ad6a04d22c5f028691ae6062bbc08595ff1fcba278b3c482e46c9'
COLUMNS={
 'marginal-quartic-views.csv':['view_id','w','mean','marginal_b','status','third_derivative','fourth_derivative','second_harmonic_coefficient','reduced_quartic','parent_band_status','parent_critical_lower','parent_critical_upper','amplitude','second_harmonic_amplitude','energy_lower','energy_upper','b_band_lower','b_band_upper'],
 'marginal-quartic-loci.csv':['w','status','q_lower','q_upper','lower_spinodal_mean_lower','lower_spinodal_mean_upper','lower_zero_quartic_mean_lower','lower_zero_quartic_mean_upper','upper_zero_quartic_mean_lower','upper_zero_quartic_mean_upper','negative_quartic_bands','positive_quartic_bands'],
 'marginal-quartic-source-states.csv':['case_id','w','mean','b','first_hessian','status']}
def outward(value,upper=False,places=12):
    x=Q(value)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)
def analyze():
    p=record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json');counts=domain.verify(report,p,FREEZE)
    assert audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json') and audit['counts']==counts and audit['summary']==report['counts']
    tables={n:[] for n in COLUMNS};examples=[];locus_examples=[]
    for row in report['rows']:
        c=row['normal_form'] or {};t=row['finite_trial'] or {};old=row['parent_view'];band=t.get('strict_local_non_global_open_band',['','']);energy=t.get('energy_interval',['',''])
        values=[*[row[k] for k in ['view_id','w','mean','marginal_b','status']],*[c.get(k,'') for k in ['third_derivative','fourth_derivative','second_harmonic_coefficient','reduced_quartic']],old['metastable_band_status'],*old['all_field_critical_b_interval'],t.get('amplitude',''),t.get('second_harmonic_amplitude',''),*energy,*band]
        tables['marginal-quartic-views.csv'].append(dict(zip(COLUMNS['marginal-quartic-views.csv'],values,strict=True)))
        if t:examples.append({'view_id':row['view_id'],'w':row['w'],'mean':row['mean'],'marginal_b':row['marginal_b'],'quartic':c['reduced_quartic'],'amplitude':t['amplitude'],
            'b_lower_outward':outward(band[0]),'b_upper_outward':outward(band[1],True),'b_upper_inner_display':outward(band[1]),'energy_lower_outward':outward(energy[0]),'energy_upper_outward':outward(energy[1],True),
            'parent_already_had_band':old['metastable_band_status']=='BAND_CERTIFIED','extends_parent_band':Q(band[1])>Q(old['catalog_critical_b_interval'][0])})
    for locus in report['loci']:
        values=[locus['w'],locus['status'],*locus.get('q_interval',['','']),*locus.get('lower_mean_positive_b_boundary_interval',['','']),*locus.get('lower_mean_zero_quartic_interval',['','']),*locus.get('upper_mean_zero_quartic_interval',['','']),locus.get('negative_quartic_open_mean_bands',0),locus.get('positive_quartic_open_mean_band',0)]
        tables['marginal-quartic-loci.csv'].append(dict(zip(COLUMNS['marginal-quartic-loci.csv'],values,strict=True)))
        if locus['status']=='CONTINUOUS_LOCUS_ENCLOSED':locus_examples.append({'w':locus['w'],'mspin_lower_outward':outward(locus['lower_mean_positive_b_boundary_interval'][0]),'mspin_upper_outward':outward(locus['lower_mean_positive_b_boundary_interval'][1],True),
            'mzero_lower_outward':outward(locus['lower_mean_zero_quartic_interval'][0]),'mzero_upper_outward':outward(locus['lower_mean_zero_quartic_interval'][1],True)})
    tables['marginal-quartic-source-states.csv']=[{k:r[k] for k in COLUMNS['marginal-quartic-source-states.csv']} for r in report['source_rows']]
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json']},'counts':report['counts'],'audit_counts':counts,
        'examples':examples,'locus_examples':locus_examples,'source_state_statuses':dict(Counter(r['status'] for r in report['source_rows'])),'old_ramp_band_lower_bounds_improved':sum(e['extends_parent_band'] for e in examples),
        'CSV':{n:{'sha256':hashlib.sha256(v).hexdigest(),'data_rows':len(tables[n])} for n,v in payloads.items()},
        'global_column_scope':'NOT_DETERMINED is the quartic reduction only;all parent global proofs and1470point labels remain authoritative and unchanged.',
        'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}
    return result,tables,payloads
def main(check):
    result,_,payloads=analyze();payloads['marginal-quartic-analysis.json']=record.encoded(result)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':result['counts'],'examples':result['examples'],'loci':result['locus_examples'],'CSV':result['CSV']})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
