"""Complete-report forgeries and metadata integrity for the input-only study."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/matched-current-design-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
FREEZE='c567104bcdf23636aecc78d4c01ca3834ff42a9b03b2f9895f21a4fac40d0ffd'

def negative(check):
    import audit
    audit.independent_process();settings=common.checked(FREEZE);original=common.load(STAGE/'results/study.json');controls=[]
    for label in ('missing_design','duplicated_pattern','reordered_patterns','retention','known_score','free_score','rank','minimum','resources','missing_winner','reference','zero_direction'):
        altered=deepcopy(original);row=altered['rows'][0]
        if label=='missing_design':altered['rows'].pop()
        elif label=='duplicated_pattern':altered['rows'][1]['pattern']=row['pattern']
        elif label=='reordered_patterns':altered['rows'][0],altered['rows'][1]=altered['rows'][1],altered['rows'][0]
        elif label=='retention':altered['retentions'][0]=common.Q(1,3)
        elif label=='known_score':row['gain_known_initial_A2'][0]+=1
        elif label=='free_score':row['gain_free_initial_A2'][0]+=1
        elif label=='rank':row['nuisance_rank_free'][0]-=1
        elif label=='minimum':row['worst_gain_free_initial_A2']+=1
        elif label=='resources':altered['matched_resources']['charge_As']+=1
        elif label=='missing_winner':altered['optima']['free_initial']['all_maximizing_patterns']=[]
        elif label=='reference':altered['references']['early_block']['worst_gain_free_initial_A2']+=1
        elif label=='zero_direction':
            next(r for r in altered['rows'] if r['pattern']=='101010101010')['gain_free_initial_A2'][0]=common.Q(1,10000)
        try:audit.inspect(settings,altered)
        except (ValueError,AssertionError) as exc:
            controls.append({'control':label,'rejected':True,'error_type':type(exc).__name__,'reason':str(exc)});continue
        raise AssertionError('forged complete report accepted: '+label)
    audit.independent_process();result={'status':'PASS','complete_report_tamper_rejections':len(controls),'checks':controls,
        'control_source_sha256':common.sha(Path(__file__)),'primary_modules_imported':False}
    p=OUT/'input-design-negative-reports.json'
    if check:assert p.read_bytes()==common.encoded(result)
    else:common.write(p,result)
    print({'status':'PASS','complete_report_tamper_rejections':len(controls)})

def contracts(check):
    common.checked(FREEZE);sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
              'audit':STAGE/'results/audit.json','analysis':OUT/'input-design-analysis.json'};refusals=[]
    for name,p in payloads.items():
        target=OUT/('input-design-'+name+'.artifact.json')
        if check:record=common.load(target)
        else:
            record={'schema_version':'0.1.0','artifact_id':'EN-02:matched-current-design:1.0.0:'+name,'project_id':'EN-02',
                    'artifact_type':'MatchedCurrent'+name.title().replace('-',''),'producer_version':'sha256:'+FREEZE,
                    'payload_path':str(p.relative_to(OWNER)),'payload_sha256':common.sha(p),'payload_schema':'en02/pulse-profile-'+name+'/1.0.0',
                    'evidence_class':'derived','units':{'profile_squared_gain':'A^2','current':'A','time':'s','charge':'A*s'},
                    'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+FREEZE,
                                  'source_refs':['urn:sha256:'+common.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
                    'limitations':['Authored exact finite current library and four known-retention cards with an anchored quadratic-charge oneRCfamily;no observed voltage fit,new cells or physical experiment.',
                                   'Unconstrained nuisance profiles quantify deterministic model separation,not measured parameter confidence,noise coverage or a hardware optimum.',
                                   'Matched charge,peak and integralI^2 do not establish equal actual energy,heat,temperature or aging.',
                                   'Postcapture alternating-input identity explains a model null direction;it is not an additional preregistered result or general unknown-tau identification claim.',
                                   'Producer version is the exact source-freeze SHA;the human release name inside the payload contains the physical term current,which legacy FND-01 treats as a mutable token.',
                                   'FND checks metadata and raw integrity,not physics or authenticity. New-cell source acquisition,physical qualification,source export and fresh install remain separate gates.']}
            errors=validate(record,'artifact',root=OWNER)
            if errors:raise AssertionError(errors)
            common.write(target,record)
        errors=validate(record,'artifact',root=OWNER)
        if errors:raise AssertionError(errors)
        assert record['payload_sha256']==common.sha(p) and record['producer_version']=='sha256:'+FREEZE
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('producer_version','main')]:
            altered=deepcopy(record);altered[field]=value;errors=validate(altered,'artifact',root=OWNER);assert errors
            refusals.append({'artifact':name,'field':field,'codes':sorted({e['code'] for e in errors})})
    result={'status':'PASS','envelopes':5,'tamper_rejections':len(refusals),'checks':refusals,'physical_validation':False,'fresh_installation':False}
    p=OUT/'input-design-fnd.json'
    if check:assert p.read_bytes()==common.encoded(result)
    else:common.write(p,result)
    print({'status':'PASS','envelopes':5,'tamper_rejections':len(refusals)})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('negative','contracts'));parser.add_argument('--check',action='store_true');args=parser.parse_args()
    (negative if args.mode=='negative' else contracts)(args.check)
