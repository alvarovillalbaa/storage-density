"""Whole-result corruption controls and source-aware FND exchanges."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/ocv-relaxation-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='cdb84c3f26ab65750e1c4861c800f7d3fa958d56b5f8993e71787ea5214d8511'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-file',lambda d:d['files'].pop()),('missing-trace',lambda d:d['traces'].pop()),
        ('missing-pair',lambda d:d['nominal_SOC_pairs'].pop()),('clock-rounding-erasure',lambda d:d['files'][0].update(clock_residual_h_exact='1')),
        ('series-hash',lambda d:d['traces'][0].update(canonical_time_voltage_sha256='0'*64)),
        ('anchor-voltage',lambda d:d['traces'][0]['anchors'][0].update(voltage_V_exact='0')),
        ('suffix-maximum',lambda d:d['traces'][0]['anchors'][0].update(maximum_later_sample_24h_reference_error_V_exact='0')),
        ('settling-index',lambda d:d['traces'][0]['finite_record_settling'][0].update(earliest_source_index=0)),
        ('last-window-range',lambda d:d['traces'][0]['last_window'].update(range_V_exact='1')),
        ('nominal-gap',lambda d:d['nominal_SOC_pairs'][0].update(charge_minus_discharge_24h_V_exact='0')),
        ('pair-anchor',lambda d:d['nominal_SOC_pairs'][0]['anchors'][0].update(gap_change_from_24h_V_exact='0')),
        ('equilibrium-promotion',lambda d:d.update(asymptotic_equilibrium_identified=True))]
    checks=[]
    for label,change in mutations:
        obj=copy.deepcopy(original);change(obj)
        try:audit.verify(obj,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),
        'study_sha256':record.sha(STAGE/'results/study.json'),'primary_model_or_study_imported':False}
    path=OUT/'ocv-relaxation-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);s=record.load(STAGE/'results/study.json');acq=record.load(STAGE/'acquisition.json');specs=record.load(STAGE/'inputs.json')['files']
    receipt=OUT/'ocv-relaxation-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/ocv-relaxation-v1/';label_by_path={sp['path']:sp['id'] for sp in specs}
    metadata={'raw/LICENSE':'license','raw/CITATION.cff':'citation','raw/ocv-relaxation-24h__README.md':'metadata'}
    payloads=[(label_by_path.get(r['local_path'],metadata.get(r['local_path'])),prefix+r['local_path'],'literature') for r in acq['rows']]
    payloads += [(label,path,'derived') for label,path in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),
        ('acquisition',prefix+'acquisition.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/ocv-relaxation-analysis.json')]]
    units={'source_time_h':'h','time_s':'s','voltage':'V','nominal_SOC':'percent','tolerance':'V'}
    limits=['Source-exposed finite-rest full-cell records;18traces share two publisher battery labels. No authenticated serials,actual SOC/stoichiometry or independent physical replicates.',
        'The last24hpoint is a finite reference,not identified asymptotic equilibrium. Stored-suffix settling is retrospective and discrete,not online or continuous-time stabilization.',
        'Nominal-label charge/discharge differences do not identify intrinsic thermodynamic hysteresis,electrode chemical potential or regular-solution parameters.',
        'Publisher README supplies method context;workbook/Header not read. Git object checks verify digital identity,not metrology. No new measurements,pack energy,chemistry ranking or operating authority.',
        'CC-BY-4.0 source attribution and original license retained;raw bodies unchanged. This derived analysis implies no author endorsement.']
    artifacts=[];datasets=[];checks=[];by_label={}
    def errors(obj,kind):
        found=validate(obj,kind,root=OWNER)+verify_payloads(obj,root=OWNER)
        if kind=='artifact' and obj['units']!=units:found+=[{'code':'finite_rest_unit_contract','path':'units'}]
        return found
    for label,path,evidence in payloads:
        assert label
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:ocv-relaxation:1.0.0:'+label,'project_id':'EN-02','artifact_type':'FiniteRestLFPEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'en02/ocv-relaxation/'+label+'/1.0.0','payload_path':path,'payload_sha256':record.sha(OWNER/path),
            'units':units,'evidence_class':evidence,'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['https://github.com/BulyK47/battery-datasets/tree/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/ocv-relaxation-24h','https://doi.org/10.21227/651q-8v82','https://doi.org/10.3390/batteries11050186'],
                'parent_artifact_ids':[]},'limitations':limits}
        assert not errors(obj,'artifact'),errors(obj,'artifact');path=OUT/('ocv-relaxation-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)});by_label[label]=obj
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['voltage']='cycle'
            found=errors(fake,'artifact');assert found;checks.append({'id':label,'kind':'artifact','tamper':kind,'rejected':True,'structured_errors':found})
    for spec in specs:
        asset=by_label[spec['id']];file=next(f for f in s['files'] if f['id']==spec['id'])
        source_path=next(r['source_path'] for r in acq['rows'] if r['local_path']==spec['path'])
        obj={'schema_version':'0.1.0','dataset_id':'EN-02:ocv-relaxation:1.0.0:dataset:'+spec['id'],'project_id':'EN-02',
            'payload':{'artifact_id':asset['artifact_id'],'sha256':asset['payload_sha256'],'hash_scope':'payload','locator':asset['payload_path']},
            'source_url':'https://github.com/BulyK47/battery-datasets/blob/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/'+source_path,
            'source_version':'ec8f3f3bc0898bb440432cb11a434250d6bcbb0c;sha256:'+asset['payload_sha256'],'accessed_on':'2026-11-19','evidence_class':'literature',
            'rights':{'status':'permission_confirmed','basis':'Publisher pinned LICENSE declaresCC-BY-4.0;authors,DOI,publication and unmodified sources retained with attribution.',
                'allowed_uses':['local research with attribution','derived analysis with attribution'],'redistribution':'allowed'},
            'sensitivity':'public_nonpersonal','row_count':file['source_rows'],'splits':[{'name':'source_exposed_descriptive','record_ids':[spec['id']+':source-row:'+str(i) for i in range(file['source_rows'])]}],
            'split_policy':{'grouping_key':'publisher_battery_label_and_conditioning_file;not_independent_sample','time_policy':'Retain every printed source time;finite-endpoint retrospective descriptors are not causal features.',
                'deduplication_policy':'All source rows and columns retained;different SOC/conditioning traces share source battery labels,not independent specimen draws.',
                'holdout_access_policy':'All selected source bodies exposed before analysis freeze;no untouched validation claimed.'},'parent_dataset_ids':[],'limitations':limits}
        assert not errors(obj,'dataset'),errors(obj,'dataset');path=OUT/('ocv-relaxation-'+spec['id']+'.dataset.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        datasets.append({'path':path.name,'sha256':record.sha(path),'source_rows':file['source_rows']})
        for kind in ['hash','row-count','duplicate-locator']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload']['sha256']='0'*64
            elif kind=='row-count':fake['row_count']-=1
            else:fake['splits'][0]['record_ids'][1]=fake['splits'][0]['record_ids'][0]
            found=errors(fake,'dataset');assert found;checks.append({'id':spec['id'],'kind':'dataset','tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'datasets':datasets,'structured_tamper_refusals':len(checks),'checks':checks,
        'source_row_locators':sum(d['source_rows'] for d in datasets),'voltage_samples':s['counts']['voltage_samples'],'publisher_battery_labels':2,
        'independent_physical_specimens_claimed':False,'new_primary_measurements':0,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'datasets':len(datasets),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
